"""
PhytoVision — Grounded Botanical Chatbot Service
Uses plants.json and data/species_enrichment.json as the primary knowledge source.
Provides a deterministic, keyless retrieval-based response engine with optional
external LLM synthesis only when an API key is explicitly configured in env.
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from dotenv import dotenv_values, load_dotenv
from groq import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    Groq,
    RateLimitError,
)

from model_utils import (
    _PLANT_NAME_ALIASES,
    format_species_name,
    get_species_enrichment,
    load_class_names,
    load_plants_json,
)

_ROOT_DIR = Path(__file__).resolve().parent.parent
_ROOT_ENV_PATH = _ROOT_DIR / ".env"
_DEFAULT_FREE_MODEL = "openai/gpt-oss-20b"
_GROQ_CLIENT_CACHE: Dict[str, Groq] = {}

if _ROOT_ENV_PATH.is_file():
    load_dotenv(_ROOT_ENV_PATH, override=False)


def _resolve_groq_config() -> Tuple[str, str]:
    """Read GROQ_API_KEY and GROQ_MODEL safely from env / root .env without logging secrets."""
    env_key = os.getenv("GROQ_API_KEY", "").strip()
    env_model = os.getenv("GROQ_MODEL", "").strip()
    if _ROOT_ENV_PATH.is_file() and (not env_key or not env_model):
        file_vals = dotenv_values(_ROOT_ENV_PATH)
        if not env_key:
            env_key = (file_vals.get("GROQ_API_KEY") or "").strip()
        if not env_model:
            env_model = (file_vals.get("GROQ_MODEL") or "").strip()
    return env_key, (env_model or _DEFAULT_FREE_MODEL)


def _get_groq_client(api_key: str) -> Groq:
    """Return a reusable official Groq SDK client instance for the configured key."""
    client = _GROQ_CLIENT_CACHE.get(api_key)
    if client is None:
        client = Groq(api_key=api_key, timeout=12.0, max_retries=0)
        _GROQ_CLIENT_CACHE[api_key] = client
    return client


_EXTRA_ALIASES = {
    "chikoo": "Chikku (Sapodilla)",
    "sapodilla": "Chikku (Sapodilla)",
    "sapota": "Chikku (Sapodilla)",
    "pitaya": "Dragon Fruit",
    "kamalam": "Dragon Fruit",
    "seb": "Apple",
    "kela": "Banana",
    "nariyal": "Coconut",
    "angoor": "Grapes",
    "amrood": "Guava",
    "kathal": "Jackfruit",
    "nimbu": "Lemon",
    "aam": "Mango",
    "santara": "Orange",
    "papita": "Papaya",
    "ananas": "Pineapple",
    "anar": "Pomegranate",
    "tarbooz": "Watermelon",
}


def _find_matching_species_multi(query: str, plants: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return all plants.json records matched in the query (preserves appearance order)."""
    q = query.lower()
    by_name = {p.get("common_name", "").lower(): p for p in plants}
    hits: List[Tuple[int, Dict[str, Any]]] = []
    seen_ids: set[Any] = set()

    # Collect alias + name positions so comparison questions preserve query order
    candidates: List[Tuple[str, Dict[str, Any]]] = []
    for alias_map in (_PLANT_NAME_ALIASES, _EXTRA_ALIASES):
        for alias, canonical in alias_map.items():
            target = by_name.get(canonical.lower())
            if target is not None:
                candidates.append((alias.lower(), target))

    for p in plants:
        cname = p.get("common_name", "").lower()
        base_name = cname.split("(")[0].strip()
        sci = p.get("scientific_name", "").lower()
        hindi = ((p.get("other_names") or {}).get("hindi") or "").lower()
        for tok in (cname, base_name, sci, hindi):
            if tok:
                candidates.append((tok, p))

    for tok, p in candidates:
        m = re.search(rf"\b{re.escape(tok)}\b", q)
        if m:
            pid = p.get("id") or p.get("common_name")
            if pid not in seen_ids:
                seen_ids.add(pid)
                hits.append((m.start(), p))

    hits.sort(key=lambda pair: pair[0])
    return [p for _, p in hits]


def _find_matching_species(query: str, plants: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    matches = _find_matching_species_multi(query, plants)
    return matches[0] if matches else None


def _get_varieties_block(plant: Dict[str, Any], enrichment: Dict[str, Any]) -> Tuple[bool, str, List[Dict[str, Any]]]:
    """Read fruit variety data primarily from expanded plants.json, falling back to enrichment."""
    fv = plant.get("fruit_varieties")
    if isinstance(fv, dict):
        return (
            bool(fv.get("produces_edible_culinary_fruit", False)),
            str(fv.get("note") or ""),
            list(fv.get("cultivars") or []),
        )
    enr_vars = list(enrichment.get("fruit_varieties") or [])
    return (
        bool(enrichment.get("is_fruit_crop", False)),
        str(enrichment.get("variety_note") or ""),
        enr_vars,
    )


def _get_references_list(plant: Dict[str, Any], enrichment: Dict[str, Any]) -> List[Dict[str, Any]]:
    refs = plant.get("references")
    if isinstance(refs, list) and refs:
        return refs
    return list(enrichment.get("reference_links") or [])


def _build_grounded_context(plant: Dict[str, Any], enrichment: Dict[str, Any]) -> str:
    cult = plant.get("cultivation") or {}
    uses = plant.get("uses") or {}
    ident = plant.get("identification") or {}
    care = plant.get("plant_care") or {}
    safety = plant.get("safety") or {}

    is_fruit, var_note, cultivars = _get_varieties_block(plant, enrichment)
    if is_fruit and cultivars:
        var_lines = []
        for v in cultivars:
            desc = v.get("distinguishing_features") or v.get("characteristics") or ""
            details = ", ".join(
                bit
                for bit in (
                    v.get("colour_and_size"),
                    v.get("flavour_and_texture"),
                    desc,
                    f"Regions: {v['cultivation_regions']}" if v.get("cultivation_regions") else "",
                    f"Uses: {v['common_uses']}" if v.get("common_uses") else "",
                )
                if bit
            )
            var_lines.append(f"{v.get('name')}: {details}")
        var_text = " | ".join(var_lines)
    else:
        var_text = var_note or "Not applicable (no edible culinary cultivars listed)."

    leaf_id = ident.get("leaf") or {}
    flw_id = ident.get("flower") or {}
    stm_id = ident.get("stem_or_trunk") or {}
    frt_id = ident.get("fruit") or {}

    refs = ", ".join(f"{r['label']}: {r['url']}" for r in _get_references_list(plant, enrichment))
    return (
        f"Common Name: {plant.get('common_name')} (Hindi: {(plant.get('other_names') or {}).get('hindi', 'N/A')})\n"
        f"Scientific Name: {plant.get('scientific_name')} | Family: {plant.get('family')} | "
        f"Type: {plant.get('plant_type')} | Category: {plant.get('category')} | Native: {plant.get('native_region')}\n"
        f"Identification - Leaf: {leaf_id.get('shape_and_arrangement', 'N/A')} {leaf_id.get('texture_and_features', '')}\n"
        f"Identification - Flower: {flw_id.get('appearance_and_structure', 'N/A')} {flw_id.get('flowering_characteristics', '')}\n"
        f"Identification - Stem/Trunk: {stm_id.get('bark_and_habit', 'N/A')} {stm_id.get('distinguishing_features', '')}\n"
        f"Identification - Fruit: {frt_id.get('botanical_type', 'N/A')} — {frt_id.get('appearance_and_structure', '')} "
        f"Note: {frt_id.get('botanical_vs_culinary_note', '')}\n"
        f"Parts Used: {', '.join(plant.get('parts_used', []))}\n"
        f"Key Compounds: {', '.join(plant.get('key_compounds', []))}\n"
        f"Fruit Varieties (Edible fruit={is_fruit}): {var_text}\n"
        f"Cultivation - Climate: {cult.get('climate_requirements', 'N/A')} | Soil: {cult.get('soil_preferences', 'N/A')} | "
        f"Watering: {cult.get('watering', 'N/A')} | Sunlight: {cult.get('sunlight', 'N/A')} | "
        f"Propagation: {cult.get('propagation_methods', 'N/A')} | Fertilizers: {cult.get('fertilizers', 'N/A')} | "
        f"Harvest: {cult.get('harvesting_and_maturity', 'N/A')} | Coastal note: {cult.get('mangalore_climate_note', 'N/A')}\n"
        f"Plant Care - Pests: {', '.join(care.get('common_pests', [])) or 'N/A'} | "
        f"Diseases: {', '.join(care.get('common_diseases', [])) or 'N/A'} | "
        f"Prevention: {care.get('prevention_and_management', 'N/A')} | "
        f"Problems: {care.get('common_cultivation_problems', 'N/A')}\n"
        f"Uses - Culinary: {uses.get('culinary', 'N/A')} | Agricultural: {uses.get('agricultural', 'N/A')} | "
        f"Ecological: {uses.get('ecological', 'N/A')} | Traditional: {uses.get('traditional_uses', 'N/A')} | "
        f"Scientific Evidence: {uses.get('scientific_evidence_note', uses.get('medicinal', 'N/A'))}\n"
        f"Safety - Toxic/Irritants: {safety.get('known_toxic_parts_or_irritants', plant.get('cautions', 'N/A'))} | "
        f"Food Safety: {safety.get('food_safety_considerations', 'N/A')} | "
        f"Medical Caution: {safety.get('medical_caution', 'N/A')}\n"
        f"References: {refs}"
    )


def _detect_topics(q_lower: str) -> Dict[str, bool]:
    asked_part = any(
        k in q_lower
        for k in ("leaf", "leaves", "foliage", "flower", "blossom", "bloom", "stem", "trunk", "bark", "pseudostem", "cladode", "fruit", "identif", "morpholog", "appear", "look like")
    )
    asked_variety = any(k in q_lower for k in ("variet", "cultivar", "type of", "types of", "breed", "alphonso", "kesar", "mallika", "nendran", "yelakki", "bhagwa", "arkamanik", "arka manik"))
    asked_cult = any(k in q_lower for k in ("grow", "water", "sun", "fertil", "soil", "prune", "climate", "mangalore", "cultivat", "propagat", "graft", "seed", "harvest", "mature", "plant"))
    asked_care = any(k in q_lower for k in ("pest", "disease", "insect", "fung", "rot", "wilt", "mildew", "canker", "fly", "borer", "problem", "care", "manage"))
    asked_uses = any(k in q_lower for k in ("use", "culinar", "cook", "eat", "benefit", "medic", "nutrit", "tradit", "scien", "compound", "health", "ecolog", "agricult"))
    asked_safety = any(k in q_lower for k in ("caution", "safe", "toxic", "poison", "allerg", "irrit", "latex", "pregnan", "dog", "side effect", "risk"))
    asked_char = any(k in q_lower for k in ("native", "origin", "family", "scientific", "what is", "about", "describe", "overview"))
    is_general = not (asked_part or asked_variety or asked_cult or asked_care or asked_uses or asked_safety or asked_char)
    return {
        "part": asked_part or is_general,
        "variety": asked_variety or is_general,
        "cult": asked_cult or is_general,
        "care": asked_care or is_general,
        "uses": asked_uses or is_general,
        "safety": asked_safety or is_general,
        "char": asked_char or is_general,
    }


def _format_keyless_answer(question: str, plant: Dict[str, Any], enrichment: Dict[str, Any]) -> str:
    q = question.lower()
    topics = _detect_topics(q)
    cname = plant.get("common_name", "Unknown")
    sci = plant.get("scientific_name", "N/A")
    fam = plant.get("family", "N/A")
    cult = plant.get("cultivation") or {}
    uses = plant.get("uses") or {}
    ident = plant.get("identification") or {}
    care = plant.get("plant_care") or {}
    safety = plant.get("safety") or {}
    is_fruit, var_note, cultivars = _get_varieties_block(plant, enrichment)
    refs = _get_references_list(plant, enrichment)

    sections: List[str] = [f"**🌿 {cname}** (*{sci}*, Family: **{fam}**)"]

    if topics["char"]:
        sections.append(
            f"- **Overview:** {plant.get('plant_type', 'N/A')} ({plant.get('category', 'N/A')}), "
            f"native to {plant.get('native_region', 'N/A')}. "
            f"Parts used: {', '.join(plant.get('parts_used', [])) or 'N/A'}. "
            f"Key compounds: {', '.join(plant.get('key_compounds', [])) or 'N/A'}."
        )

    if topics["part"] and ident:
        want_leaf = any(w in q for w in ("leaf", "leaves", "foliage"))
        want_flower = any(w in q for w in ("flower", "blossom", "bloom"))
        want_stem = any(w in q for w in ("stem", "trunk", "bark", "pseudostem", "cladode"))
        want_fruit = "fruit" in q and not any(w in q for w in ("variet", "cultivar"))
        all_parts = not (want_leaf or want_flower or want_stem or want_fruit)

        part_lines = []
        if all_parts or want_leaf:
            lf = ident.get("leaf") or {}
            part_lines.append(f"  - *Leaf:* {lf.get('shape_and_arrangement', 'Not recorded')} {lf.get('texture_and_features', '')}")
        if all_parts or want_flower:
            fl = ident.get("flower") or {}
            part_lines.append(f"  - *Flower:* {fl.get('appearance_and_structure', 'Not recorded')} {fl.get('flowering_characteristics', '')}")
        if all_parts or want_stem:
            st_m = ident.get("stem_or_trunk") or {}
            part_lines.append(f"  - *Stem / Trunk:* {st_m.get('bark_and_habit', 'Not recorded')} {st_m.get('distinguishing_features', '')}")
        if all_parts or want_fruit:
            fr = ident.get("fruit") or {}
            part_lines.append(
                f"  - *Fruit ({fr.get('botanical_type', 'Botanical fruit')}):* "
                f"{fr.get('appearance_and_structure', 'Not recorded')} {fr.get('botanical_vs_culinary_note', '')}"
            )
        if part_lines:
            sections.append("- **Plant Identification Traits:**\n" + "\n".join(part_lines))

    if topics["variety"]:
        if is_fruit and cultivars:
            v_lines = []
            for v in cultivars:
                summary = v.get("distinguishing_features") or v.get("characteristics") or ""
                bits = [
                    b
                    for b in (
                        v.get("colour_and_size"),
                        v.get("flavour_and_texture"),
                        summary,
                        f"Regions: {v['cultivation_regions']}" if v.get("cultivation_regions") else "",
                        f"Uses: {v['common_uses']}" if v.get("common_uses") else "",
                    )
                    if b
                ]
                v_lines.append(f"  - **{v['name']}:** {'; '.join(bits)}")
            sections.append("- **Fruit Varieties & Cultivars:**\n" + "\n".join(v_lines))
        elif var_note:
            sections.append(f"- **Fruit Varieties:** {var_note}")

    if topics["cult"]:
        sections.append(
            "- **Cultivation Guidance:**\n"
            f"  - *Climate:* {cult.get('climate_requirements', 'Not specified')}\n"
            f"  - *Soil:* {cult.get('soil_preferences', 'Not specified')}\n"
            f"  - *Watering:* {cult.get('watering', 'Not specified')}\n"
            f"  - *Sunlight:* {cult.get('sunlight', 'Not specified')}\n"
            f"  - *Propagation:* {cult.get('propagation_methods', 'Not specified')}\n"
            f"  - *Fertilizers:* {cult.get('fertilizers', 'Not specified')}\n"
            f"  - *Harvesting:* {cult.get('harvesting_and_maturity', 'Not specified')}\n"
            f"  - *Coastal / Mangalore Note:* {cult.get('mangalore_climate_note', 'Not specified')}"
        )

    if topics["care"] and care:
        sections.append(
            "- **Plant Care (Pests, Diseases & Issues):**\n"
            f"  - *Common Pests:* {', '.join(care.get('common_pests', [])) or 'Not recorded'}\n"
            f"  - *Common Diseases:* {', '.join(care.get('common_diseases', [])) or 'Not recorded'}\n"
            f"  - *Prevention & Management:* {care.get('prevention_and_management', 'Not recorded')}\n"
            f"  - *Common Problems:* {care.get('common_cultivation_problems', 'Not recorded')}"
        )

    if topics["uses"]:
        sections.append(
            "- **Uses & Evidence:**\n"
            f"  - *Culinary:* {uses.get('culinary', 'Not specified')}\n"
            f"  - *Agricultural:* {uses.get('agricultural', 'Not specified')}\n"
            f"  - *Ecological:* {uses.get('ecological', 'Not specified')}\n"
            f"  - *Traditional Uses:* {uses.get('traditional_uses', uses.get('medicinal', 'Not specified'))}\n"
            f"  - *Scientific Evidence Note:* {uses.get('scientific_evidence_note', 'Information only — not medical advice.')}"
        )

    if topics["safety"]:
        sections.append(
            "- **Safety & Cautions:**\n"
            f"  - *Toxic Parts / Irritants:* {safety.get('known_toxic_parts_or_irritants', plant.get('cautions', 'Not recorded'))}\n"
            f"  - *Food Safety:* {safety.get('food_safety_considerations', 'Wash fresh produce thoroughly before use.')}\n"
            f"  - *Medical Caution:* {safety.get('medical_caution', 'Do not use plants as substitutes for medical treatment.')}"
        )

    if refs:
        ref_md = " · ".join(f"[{r['label']}]({r['url']})" for r in refs)
        sections.append(f"- **References:** {ref_md}")

    return "\n\n".join(sections)


def _format_comparison_answer(question: str, matched_list: List[Dict[str, Any]]) -> str:
    """Side-by-side keyless comparison across two or three matched species."""
    q = question.lower()
    topics = _detect_topics(q)
    headers = " vs. ".join(f"**{p['common_name']}** (*{p['scientific_name']}*)" for p in matched_list)
    blocks: List[str] = [f"**🌿 Botanical Comparison: {headers}**"]

    for p in matched_list:
        cname = p.get("common_name", "Unknown")
        enr = get_species_enrichment(cname)
        ident = p.get("identification") or {}
        cult = p.get("cultivation") or {}
        uses = p.get("uses") or {}
        safety = p.get("safety") or {}
        is_fruit, var_note, cultivars = _get_varieties_block(p, enr)

        lines = [f"**{cname}** (*{p.get('scientific_name', 'N/A')}*, {p.get('family', 'N/A')})"]
        lines.append(f"- *Habit & Native:* {p.get('plant_type', 'N/A')}, native to {p.get('native_region', 'N/A')}.")
        if topics["part"] and ident:
            fr = ident.get("fruit") or {}
            lf = ident.get("leaf") or {}
            lines.append(f"- *Leaf:* {lf.get('shape_and_arrangement', 'N/A')}")
            lines.append(f"- *Fruit ({fr.get('botanical_type', 'Fruit')}):* {fr.get('appearance_and_structure', 'N/A')}")
        if topics["variety"]:
            if is_fruit and cultivars:
                lines.append(f"- *Varieties:* {', '.join(v['name'] for v in cultivars)}")
            else:
                lines.append(f"- *Varieties:* {var_note or 'Not applicable'}")
        if topics["cult"]:
            lines.append(f"- *Climate & Water:* {cult.get('climate_requirements', 'N/A')} Water: {cult.get('watering', 'N/A')}")
        if topics["uses"]:
            lines.append(f"- *Culinary / Primary Use:* {uses.get('culinary', uses.get('agricultural', 'N/A'))}")
        if topics["safety"]:
            lines.append(f"- *Safety:* {safety.get('known_toxic_parts_or_irritants', p.get('cautions', 'N/A'))}")
        blocks.append("\n".join(lines))

    return "\n\n".join(blocks)


def _optional_llm_answer(question: str, context: str) -> Tuple[Optional[str], str]:
    """
    Optional free-tier Groq synthesis using the official Groq Python SDK.
    Returns (reply_or_none, status_reason). Never logs or exposes API keys.
    """
    groq_key, model = _resolve_groq_config()
    if not groq_key:
        return None, "missing_key"

    try:
        client = _get_groq_client(groq_key)
        completion = client.chat.completions.create(
            model=model,
            temperature=0.2,
            max_tokens=1024,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are PhytoVision's botanical assistant. Answer strictly using the "
                        "provided grounded botanical context. Do not invent facts, medicinal claims, "
                        "or unsupported species. If something is missing from context, say so clearly."
                    ),
                },
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
            ],
        )
        content = (completion.choices[0].message.content or "").strip()
        if content:
            return content, "ok"
        return None, "empty_response"
    except AuthenticationError:
        return None, "invalid_api_key"
    except RateLimitError:
        return None, "rate_limited"
    except (APIConnectionError, APITimeoutError):
        return None, "network_error"
    except BadRequestError:
        return None, "invalid_model_or_request"
    except APIStatusError:
        return None, "api_error"
    except Exception:
        return None, "unexpected_error"


def verify_root_groq_connection() -> Dict[str, Any]:
    """
    Safe local connection verifier for the root Streamlit application.
    Never prints, logs, or returns API keys. Never simulates success without a live response.
    """
    groq_key, model = _resolve_groq_config()
    if not groq_key:
        return {
            "configured": False,
            "connected": False,
            "model": model,
            "status": "missing_key",
            "message": "GROQ_API_KEY is empty in the root .env file.",
        }

    try:
        client = _get_groq_client(groq_key)
        completion = client.chat.completions.create(
            model=model,
            temperature=0.0,
            max_tokens=200,
            messages=[{"role": "user", "content": "Reply with exactly: OK"}],
        )
        reply = (completion.choices[0].message.content or "").strip()
        return {
            "configured": True,
            "connected": bool(reply),
            "model": model,
            "status": "connected" if reply else "empty_response",
            "reply_preview": reply[:40],
        }
    except AuthenticationError:
        return {
            "configured": True,
            "connected": False,
            "model": model,
            "status": "invalid_api_key",
            "message": "Groq rejected the configured API key (authentication failed).",
        }
    except RateLimitError:
        return {
            "configured": True,
            "connected": False,
            "model": model,
            "status": "rate_limited",
            "message": "Groq free-tier rate limit reached. Try again shortly; keyless fallback remains active.",
        }
    except (APIConnectionError, APITimeoutError):
        return {
            "configured": True,
            "connected": False,
            "model": model,
            "status": "network_error",
            "message": "Network connection or timeout error reaching Groq API.",
        }
    except BadRequestError:
        return {
            "configured": True,
            "connected": False,
            "model": model,
            "status": "invalid_model_or_request",
            "message": f"Groq rejected the model or request payload (model={model}).",
        }
    except APIStatusError as exc:
        return {
            "configured": True,
            "connected": False,
            "model": model,
            "status": "api_error",
            "message": f"Groq API returned HTTP status {getattr(exc, 'status_code', 'unknown')}.",
        }
    except Exception:
        return {
            "configured": True,
            "connected": False,
            "model": model,
            "status": "unexpected_error",
            "message": "Unexpected error while verifying Groq connection.",
        }


def answer_botanical_question(
    question: str,
    active_species: Optional[str] = None,
) -> Tuple[str, Dict[str, Any]]:
    """
    Answer a user question grounded in plants.json & species_enrichment.json.
    Optionally falls back to `active_species` context when the query omits a plant name.
    Returns (markdown_answer, metadata_dict). Never requires an API key.
    """
    q = (question or "").strip()
    if not q:
        return (
            "Please enter a botanical question about any of the 17 supported species, "
            "cultivation care, fruit varieties, uses, cautions, or how PhytoVision identification works.",
            {"mode": "prompt", "matched_species": None},
        )

    q_lower = q.lower()
    plants = load_plants_json()
    class_names = [format_species_name(c) for c in load_class_names()]

    # Identification scope / classifier questions
    if any(k in q_lower for k in ("which plants", "supported species", "17 species", "how does identification", "how it works", "identify")):
        if not _find_matching_species(q, plants):
            return (
                "**🌿 PhytoVision Classifier Scope (17 Species)**\n\n"
                f"The trained MobileNetV2 model identifies these **17 species**: {', '.join(class_names)}.\n\n"
                "- Input images (JPG/JPEG/PNG) are resized to **224×224 RGB** and scored across all 17 classes.\n"
                "- Any plant outside these 17 classes will still receive a forced softmax score from the model — "
                "use the **Global Plant Search** page to look up plants beyond the 17 classifier species.",
                {"mode": "keyless_scope", "matched_species": None},
            )

    matched_list = _find_matching_species_multi(q, plants)
    if not matched_list and active_species:
        contextual_hints = (
            "variet", "cultivar", "grow", "water", "sun", "fertil", "soil", "care",
            "use", "culinar", "benefit", "medic", "nutrit", "tradit", "caution", "safe",
            "toxic", "pest", "disease", "problem", "propagat", "harvest", "climate",
            "leaf", "leaves", "flower", "stem", "trunk", "fruit", "bark", "part",
            "family", "scientific", "native", "origin", "this plant", "this species",
            "it ", "its ", "tell me more",
        )
        # Only inherit context when user asks a follow-up topic, not an unrelated external plant query
        if any(h in q_lower for h in contextual_hints) and "about " not in q_lower:
            matched_list = _find_matching_species_multi(active_species, plants)

    if not matched_list:
        return (
            "**ℹ️ Information Not Found in Local Botanical Database**\n\n"
            "Your question did not match one of PhytoVision's **17 supported species** "
            f"({', '.join(class_names)}).\n\n"
            "- Try naming one of the 17 plants (e.g., *\"Mango leaf and flower traits\"*, "
            "*\"Compare Apple and Mango\"*, *\"Banana pests and diseases\"*, *\"Neem safety\"*), **or**\n"
            "- Use the **🌍 Global Plant Search** page in the sidebar to retrieve verified taxonomy "
            "and summaries from **GBIF** and **Kew POWO** for plants outside our 17-species dataset.",
            {"mode": "unavailable", "matched_species": None, "matched_species_list": []},
        )

    primary_cname = matched_list[0].get("common_name", "")
    matched_names = [p.get("common_name", "") for p in matched_list]

    if len(matched_list) >= 2:
        combined_contexts = [
            f"=== SPECIES {idx + 1}: {p.get('common_name', '')} ===\n"
            + _build_grounded_context(p, get_species_enrichment(p.get("common_name", "")))
            for idx, p in enumerate(matched_list[:3])
        ]
        context = "\n\n".join(combined_contexts)
        fallback_fn = lambda: _format_comparison_answer(q, matched_list[:3])
    else:
        enrichment = get_species_enrichment(primary_cname)
        context = _build_grounded_context(matched_list[0], enrichment)
        fallback_fn = lambda: _format_keyless_answer(q, matched_list[0], enrichment)

    llm_reply, llm_status = _optional_llm_answer(q, context)
    if llm_reply:
        return llm_reply, {
            "mode": "llm_grounded",
            "matched_species": primary_cname,
            "matched_species_list": matched_names,
            "groq_status": llm_status,
        }

    fallback_ans = fallback_fn()
    if llm_status in ("invalid_api_key", "rate_limited", "network_error", "invalid_model_or_request", "api_error"):
        fallback_ans += (
            "\n\n*_(Using verified local botanical database — Groq free-tier fallback: "
            f"`{llm_status}`.)_*"
        )
    return fallback_ans, {
        "mode": "keyless_retrieval",
        "matched_species": primary_cname,
        "matched_species_list": matched_names,
        "groq_status": llm_status,
    }
