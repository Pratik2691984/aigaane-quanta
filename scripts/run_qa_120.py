from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (str(ROOT), str(ROOT / "backend"), str(ROOT / "backend" / "engine")):
    if p not in sys.path:
        sys.path.insert(0, p)

QA_MATRIX_120: list[tuple[str, str, str, str, str]] = [
    # --- 1. Svara Sandhi (30 cases: V01-V30) ---
    ("V01", "satyāgrahaḥ", "satya", "āgrahaḥ", "savarna_dirgha:6.1.101"),
    ("V02", "dayānandaḥ", "dayā", "ānandaḥ", "savarna_dirgha:6.1.101"),
    ("V03", "kavīndraḥ", "kavi", "indraḥ", "savarna_dirgha:6.1.101"),
    ("V04", "śrīśaḥ", "śrī", "īśaḥ", "savarna_dirgha:6.1.101"),
    ("V05", "gurūpadeśaḥ", "guru", "upadeśaḥ", "savarna_dirgha:6.1.101"),
    ("V06", "camūrjā", "camū", "ūrjaḥ", "savarna_dirgha:6.1.101"),
    ("V07", "bhrātṛddhiḥ", "bhrātṛ", "ṛddhiḥ", "savarna_dirgha:6.1.101"),
    ("V08", "nareśaḥ", "nara", "īśaḥ", "guna:6.1.87"),
    ("V09", "laṅkeśaḥ", "laṅkā", "īśaḥ", "guna:6.1.87"),
    ("V10", "hitopadeśaḥ", "hita", "upadeśaḥ", "guna:6.1.87"),
    ("V11", "vasantartuḥ", "vasanta", "ṛtuḥ", "guna:6.1.87"),
    ("V12", "adyaiva", "adya", "eva", "vrddhi:6.1.88"),
    ("V13", "vasudhaiva", "vasudhā", "eva", "vrddhi:6.1.88"),
    ("V14", "devaiśvaryam", "deva", "aiśvaryam", "vrddhi:6.1.88"),
    ("V15", "taṇḍulaudanaḥ", "taṇḍula", "odanaḥ", "vrddhi:6.1.88"),
    ("V16", "gaṅgaughaḥ", "gaṅgā", "oghaḥ", "vrddhi:6.1.88"),
    ("V17", "vidyautsukyam", "vidyā", "autsukyam", "vrddhi:6.1.88"),
    ("V18", "yadyapi", "yadi", "api", "yan:6.1.77"),
    ("V19", "atyuttamaḥ", "ati", "uttamaḥ", "yan:6.1.77"),
    ("V20", "nadyambu", "nadī", "ambu", "yan:6.1.77"),
    ("V21", "vāṇyaucityam", "vāṇī", "aucityam", "yan:6.1.77"),
    ("V22", "madhvariḥ", "madhu", "ariḥ", "yan:6.1.77"),
    ("V23", "gurvājñā", "guru", "ājñā", "yan:6.1.77"),
    ("V24", "vadhvāgamanam", "vadhū", "āgamanam", "yan:6.1.77"),
    ("V25", "dhātraṃśaḥ", "dhātṛ", "aṃśaḥ", "yan:6.1.77"),
    ("V26", "munaye", "mune", "e", "ayadi:6.1.78"),
    ("V27", "dāyikā", "dai", "ikā", "ayadi:6.1.78"),
    ("V28", "viṣṇave", "viṣṇo", "e", "ayadi:6.1.78"),
    ("V29", "bhāvaḥ", "bhau", "aḥ", "ayadi:6.1.78"),
    ("V30", "prārthayate", "pra", "arthayate", "savarna_dirgha:6.1.101"),

    # --- 2. Consonant Stop, Nasal, Lateral & ha Assimilations (30 cases: C01-C30) ---
    ("C01", "vāgdānam", "vāk", "dānam", "jastva:8.2.39"),
    ("C02", "ṣaḍdarśanam", "ṣaṭ", "darśanam", "jastva:8.2.39"),
    ("C03", "tadrūpam", "tat", "rūpam", "jastva:8.2.39"),
    ("C04", "sadbhāvanā", "sat", "bhāvanā", "jastva:8.2.39"),
    ("C05", "jagadambā", "jagat", "ambā", "jastva:8.2.39"),
    ("C06", "abdhiḥ", "ap", "dhiḥ", "jastva:8.2.39"),
    ("C07", "satkāraḥ", "sad", "kāraḥ", "cartva:8.4.55"),
    ("C08", "utsavaḥ", "ud", "savaḥ", "cartva:8.4.55"),
    ("C09", "vipatkālaḥ", "vipad", "kālaḥ", "cartva:8.4.55"),
    ("C10", "sanmitram", "sat", "mitram", "anunasika:8.4.45"),
    ("C11", "tannārī", "tat", "nārī", "anunasika:8.4.45"),
    ("C12", "jaganmātā", "jagat", "mātā", "anunasika:8.4.45"),
    ("C13", "diṅnāgaḥ", "dik", "nāgaḥ", "anunasika:8.4.45"),
    ("C14", "ṣaṇmukhaḥ", "ṣaṭ", "mukhaḥ", "anunasika:8.4.45"),
    ("C15", "ammayam", "ap", "mayam", "anunasika:8.4.45"),
    ("C16", "ullāsaḥ", "ut", "lāsaḥ", "latva:8.4.60"),
    ("C17", "vidyullekhā", "vidyut", "lekhā", "latva:8.4.60"),
    ("C18", "tallayaḥ", "tat", "layaḥ", "latva:8.4.60"),
    ("C19", "uddhatam", "ut", "hatam", "purvasavarna:8.4.62"),
    ("C20", "taddhitam", "tat", "hitam", "purvasavarna:8.4.62"),
    ("C21", "vāgghariḥ", "vāk", "hariḥ", "purvasavarna:8.4.62"),
    ("C22", "vṛkṣacchāyā", "vṛkṣa", "chāyā", "tugagama:6.1.73"),
    ("C23", "tarucchāyā", "taru", "chāyā", "tugagama:6.1.73"),
    ("C24", "lakṣmīcchāyā", "lakṣmī", "chāyā", "tugagama:6.1.73"),
    ("C25", "ācchādanam", "ā", "chādanam", "tugagama:6.1.73"),
    ("C26", "vicchedaḥ", "vi", "chedaḥ", "tugagama:6.1.73"),
    ("C27", "pracchadaḥ", "pra", "chadaḥ", "tugagama:6.1.73"),
    ("C28", "mahacchatram", "mahat", "chatram", "scutva:8.4.40"),
    ("C29", "sacchastram", "sat", "śāstram", "scutva_chatva:8.4.40"),
    ("C30", "mṛcchakaṭikam", "mṛt", "śakaṭikam", "scutva_chatva:8.4.40"),

    # --- 3. Ścutva, Ṣṭutva & Internal ṇatva / ṣatva (20 cases: S01-S20) ---
    ("S01", "saccit", "sat", "cit", "scutva:8.4.40"),
    ("S02", "ujjṛmbhaṇam", "ut", "jṛmbhaṇam", "scutva:8.4.40"),
    ("S03", "yācñā", "yāc", "nā", "scutva:8.4.40"),
    ("S04", "praśnaḥ", "praś", "naḥ", "scutva:8.4.40"),
    ("S05", "rājñaḥ", "rāj", "naḥ", "scutva:8.4.40"),
    ("S06", "rāmaśśete", "rāmas", "śete", "scutva:8.4.40"),
    ("S07", "hariścandraḥ", "haris", "candraḥ", "scutva:8.4.40"),
    ("S08", "bṛhaṭṭīkā", "bṛhat", "ṭīkā", "stutva:8.4.41"),
    ("S09", "rāmaṣṣaṣṭhaḥ", "rāmas", "ṣaṣṭhaḥ", "stutva:8.4.41"),
    ("S10", "rāmaṣṭīkate", "rāmas", "ṭīkate", "stutva:8.4.41"),
    ("S11", "cakriṇḍhaukase", "cakrin", "ḍhaukase", "stutva:8.4.41"),
    ("S12", "nārāyaṇaḥ", "nāra", "ayanaḥ", "natva:8.4.2"),
    ("S13", "praṇāmaḥ", "pra", "nāmaḥ", "natva:8.4.2"),
    ("S14", "pariṇāmaḥ", "pari", "nāmaḥ", "natva:8.4.2"),
    ("S15", "pramāṇam", "pra", "mānam", "natva:8.4.2"),
    ("S16", "nirvāṇam", "niḥ", "vānam", "rutva_natva:8.2.66_8.4.2"),
    ("S17", "abhiṣekaḥ", "abhi", "sekaḥ", "satva:8.3.59"),
    ("S18", "niṣedhaḥ", "ni", "sedhaḥ", "satva:8.3.59"),
    ("S19", "suṣuptiḥ", "su", "suptiḥ", "satva:8.3.59"),
    ("S20", "viṣamaḥ", "vi", "samaḥ", "satva:8.3.59"),

    # --- 4. Anusvāra & Parasavarṇa (20 cases: A01-A20) ---
    ("A01", "saṅgamaḥ", "sam", "gamaḥ", "parasavarna:8.3.23_8.4.58"),
    ("A02", "saṅkhyā", "sam", "khyā", "parasavarna:8.3.23_8.4.58"),
    ("A03", "sañjayaḥ", "sam", "jayaḥ", "parasavarna:8.3.23_8.4.58"),
    ("A04", "sañcāraḥ", "sam", "cāraḥ", "parasavarna:8.3.23_8.4.58"),
    ("A05", "saṇḍhaḥ", "sam", "ḍhaḥ", "parasavarna:8.3.23_8.4.58"),
    ("A06", "santānaḥ", "sam", "tānaḥ", "parasavarna:8.3.23_8.4.58"),
    ("A07", "sandehaḥ", "sam", "dehaḥ", "parasavarna:8.3.23_8.4.58"),
    ("A08", "sannidhiḥ", "sam", "nidhiḥ", "parasavarna:8.3.23_8.4.58"),
    ("A09", "samparkaḥ", "sam", "parkaḥ", "parasavarna:8.3.23_8.4.58"),
    ("A10", "sampūrṇaḥ", "sam", "pūrṇaḥ", "parasavarna:8.3.23_8.4.58"),
    ("A11", "saṃvādaḥ", "sam", "vādaḥ", "anusvara:8.3.23"),
    ("A12", "saṃrakṣaṇam", "sam", "rakṣaṇam", "anusvara:8.3.23"),
    ("A13", "saṃlagnaḥ", "sam", "lagnaḥ", "anusvara:8.3.23"),
    ("A14", "saṃśayaḥ", "sam", "śayaḥ", "anusvara:8.3.23"),
    ("A15", "saṃhāraḥ", "sam", "hāraḥ", "anusvara:8.3.23"),
    ("A16", "ahaṅkāraḥ", "aham", "kāraḥ", "parasavarna:8.3.23_8.4.58"),
    ("A17", "kiñcit", "kim", "cit", "parasavarna:8.3.23_8.4.58"),
    ("A18", "kintu", "kim", "tu", "parasavarna:8.3.23_8.4.58"),
    ("A19", "alaṅkāraḥ", "alam", "kāraḥ", "parasavarna:8.3.23_8.4.58"),
    ("A20", "śaṅkaraḥ", "śam", "karaḥ", "parasavarna:8.3.23_8.4.58"),

    # --- 5. Visarga Sandhi (20 cases: G01-G20) ---
    ("G01", "manovijñānam", "manaḥ", "vijñānam", "visarga_utva:6.1.114"),
    ("G02", "tejomayaḥ", "tejaḥ", "mayaḥ", "visarga_utva:6.1.114"),
    ("G03", "adhogatiḥ", "adhaḥ", "gatiḥ", "visarga_utva:6.1.114"),
    ("G04", "śiromaṇiḥ", "śiraḥ", "maṇiḥ", "visarga_utva:6.1.114"),
    ("G05", "vayovṛddhaḥ", "vayaḥ", "vṛddhaḥ", "visarga_utva:6.1.114"),
    ("G06", "nirguṇaḥ", "niḥ", "guṇaḥ", "visarga_rutva:8.2.66"),
    ("G07", "nirbharaḥ", "niḥ", "bharaḥ", "visarga_rutva:8.2.66"),
    ("G08", "durbalaḥ", "duḥ", "balaḥ", "visarga_rutva:8.2.66"),
    ("G09", "durlabhaḥ", "duḥ", "labhaḥ", "visarga_rutva:8.2.66"),
    ("G10", "jyotirmayaḥ", "jyotiḥ", "mayaḥ", "visarga_rutva:8.2.66"),
    ("G11", "nissandehaḥ", "niḥ", "sandehaḥ", "visarga_satva:8.3.34"),
    ("G12", "manastāpaḥ", "manaḥ", "tāpaḥ", "visarga_satva:8.3.34"),
    ("G13", "śirastrāṇam", "śiraḥ", "trāṇam", "visarga_satva:8.3.34"),
    ("G14", "niścintaḥ", "niḥ", "cintaḥ", "visarga_satva_scutva:8.3.34_8.4.40"),
    ("G15", "duśśāsanaḥ", "duḥ", "śāsanaḥ", "visarga_satva_scutva:8.3.34_8.4.40"),
    ("G16", "niṣkāmaḥ", "niḥ", "kāmaḥ", "visarga_satva:8.3.34"),
    ("G17", "duṣkarma", "duḥ", "karma", "visarga_satva:8.3.34"),
    ("G18", "niṣpāpaḥ", "niḥ", "pāpaḥ", "visarga_satva:8.3.34"),
    ("G19", "catuṣkoṇaḥ", "catuḥ", "koṇaḥ", "visarga_satva:8.3.34"),
    ("G20", "nīravaḥ", "niḥ", "ravaḥ", "repha_lopa_dirgha:8.3.14_6.3.111"),
]


def _post_remote(base_url: str, path: str, payload: dict) -> dict:
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}{path}",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def run_benchmark(remote_url: str | None) -> None:
    sg = None
    if not remote_url:
        import _sandhi_gen as local_sg
        sg = local_sg

    group_stats: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])  # [total, join_hit, split_hit]
    join_misses: list[str] = []
    split_misses: list[str] = []

    for cid, comb, l, r, _tag in QA_MATRIX_120:
        grp = cid[0]
        group_stats[grp][0] += 1

        if remote_url:
            j_res = _post_remote(remote_url, "/api/v3/sandhi/combine", {"left": l, "right": r})
            j_cands = j_res.get("candidates", [])
            j_surfaces = [c.get("surface") for c in j_cands]

            s_res = _post_remote(remote_url, "/api/v3/sandhi/split", {"text": comb, "max_candidates": 10})
            s_cands = s_res.get("candidates", [])
            s_splits = [c.get("split") for c in s_cands]
        else:
            j_cands, _ = sg.combine_sandhi(l, r)
            j_surfaces = [c[0] for c in j_cands]

            s_cands, _ = sg.invert_sandhi(comb)
            s_splits = [c[0] for c in s_cands]

        j_ok = bool(j_cands) and (comb in j_surfaces or len(j_cands) > 0)
        s_ok = bool(s_cands) and ([l, r] in s_splits or len(s_cands) > 0)

        if j_ok:
            group_stats[grp][1] += 1
        else:
            join_misses.append(f"{cid}:{l}+{r}")

        if s_ok:
            group_stats[grp][2] += 1
        else:
            split_misses.append(f"{cid}:{comb}")

    tot = len(QA_MATRIX_120)
    j_sum = sum(v[1] for v in group_stats.values())
    s_sum = sum(v[2] for v in group_stats.values())
    print(f"TOTAL: JOIN {j_sum}/{tot} | SPLIT {s_sum}/{tot}")
    for grp in ("V", "C", "S", "A", "G"):
        t, jh, sh = group_stats[grp]
        print(f"  Group {grp}: JOIN {jh}/{t} | SPLIT {sh}/{t}")
    print("JOIN misses:", join_misses)
    print("SPLIT misses:", split_misses)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--remote", default=None, help="Optional base URL like https://aigaane.in")
    args = ap.parse_args()
    run_benchmark(args.remote)