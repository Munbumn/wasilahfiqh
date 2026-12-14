"""Utilitas normalisasi teks Bahasa Indonesia dan istilah fikih/Arab untuk retrieval."""

import re
from typing import Dict, List, Set

# Stopwords umum Bahasa Indonesia agar skor kemiripan fokus pada istilah substansial
INDONESIAN_STOPWORDS: Set[str] = {
    "yang", "dan", "di", "ke", "dari", "pada", "untuk", "dengan", "atau", "adalah",
    "ini", "itu", "tersebut", "dalam", "oleh", "sebagai", "jika", "bila", "apabila",
    "apakah", "bagaimana", "apa", "mengapa", "kenapa", "siapa", "kapan", "dimana",
    "saya", "aku", "kami", "kita", "anda", "kamu", "mereka", "nya", "pun", "juga",
    "akan", "telah", "sudah", "sedang", "masih", "dapat", "bisa", "bolehkah", "hukumnya",
    "secara", "bagi", "karena", "sebab", "namun", "tetapi", "tapi", "serta", "maupun",
    "agar", "supaya", "tentang", "mengenai", "menurut", "dalam", "islam", "fatwa", "mui",
    "hukum", "pakai", "menggunakan", "melakukan", "membuat", "ada", "tidak", "tak", "bukan",
    "ya", "dong", "nih", "sih", "kah", "lah", "para", "suatu", "sebuah", "antara", "atas",
}

# Pemetaan transliterasi Arab & variasi ejaan populer di ekosistem digital Indonesia
TRANSLITERATION_MAP: Dict[str, str] = {
    "syar'i": "syari",
    "syari'ah": "syariah",
    "wadi'ah": "wadiah",
    "ju'alah": "jualah",
    "tabarru'": "tabarru",
    "ta'zir": "tazir",
    "fa'idah": "faidah",
    "al-bai'": "albai",
    "bai'": "bai",
    "mabi'": "mabi",
    "sil'ah": "silah",
    "sharf": "sharf",
    "hoax": "hoaks",
    "e-money": "emoney",
    "e-wallet": "ewallet",
    "e-commerce": "ecommerce",
    "pre-order": "preorder",
    "pay later": "paylater",
    "pinjaman daring": "pinjol",
    "uang kripto": "kripto",
    "mata uang kripto": "kripto",
    "crypto": "kripto",
    "cryptocurrency": "kripto",
    "bitcoin": "kripto bitcoin",
    "dompet digital": "ewallet uang elektronik",
    "gopay": "ewallet uang elektronik",
    "ovo": "ewallet uang elektronik",
    "shopeepay": "ewallet uang elektronik",
    "dana digital": "ewallet uang elektronik",
    "medsos": "media sosial",
    "sosmed": "media sosial",
    "tiktok": "media sosial",
    "instagram": "media sosial",
    "whatsapp": "media sosial",
    "p2p": "fintech peer to peer lending",
    "fintek": "fintech",
    "pinjol": "pinjol pinjaman online",
    "affiliate": "afiliasi jualah",
    "afiliasi": "afiliasi jualah",
    "forex": "forex valuta asing sharf",
    "valas": "forex valuta asing sharf",
    "valuta asing": "forex valuta asing sharf",
    "paylater": "paylater murabahah cicilan",
    "cicilan": "cicilan murabahah",
    "preorder": "preorder salam pesanan",
    "crowdfunding": "crowdfunding urun dana",
    "urun dana": "crowdfunding urun dana",
    "judol": "judi online harta haram",
    "judi online": "judi online harta haram",
    "bunga bank": "bunga riba interest",
    "denda telat": "denda keterlambatan tazir",
    "software bajakan": "hki hak cipta perangkat lunak pembajakan",
    "aplikasi bajakan": "hki hak cipta perangkat lunak pembajakan",
    "crack": "hki hak cipta perangkat lunak pembajakan",
    "pembajakan": "hki hak cipta perangkat lunak",
    "dropship": "dropship dropshipping salam wakalah",
    "dropshipping": "dropship dropshipping salam wakalah",
    "mlm": "mlm plbs penjualan langsung berjenjang money game",
    "ponzi": "money game ponzi mlm plbs",
    "kartu kredit": "syariah card kartu kredit kafalah",
    "emas digital": "emas tidak tunai tabungan emas",
    "cicilan emas": "emas tidak tunai tabungan emas",
    "saham": "saham efek ekuitas bursa des",
    "short selling": "saham short selling bai al madum",
    "cloud": "ijarah cloud hosting saas langganan",
    "saas": "ijarah cloud hosting saas langganan",
    "hosting": "ijarah cloud hosting saas langganan",
    "jastip": "jastip wakalah ujrah kurir",
    "ojek online": "wakalah ujrah kurir transportasi",
    "payment gateway": "wakalah ujrah payment gateway",
    "startup": "mudharabah bagi hasil modal startup",
    "bagi hasil": "mudharabah bagi hasil nisbah",
    "pornografi": "pornografi pornoaksi konten digital",
    "suap": "risywah suap sogokan korupsi gratifikasi",
    "korupsi": "ghulul korupsi risywah suap gratifikasi",
    "gratifikasi": "gratifikasi hadiah pejabat risywah",
    "asuransi": "asuransi takaful tabarru",
    "wakaf uang": "wakaf uang tunai cash waqf",
    "wakaf tunai": "wakaf uang tunai cash waqf",
    "gadai": "rahn gadai syariah munah jaminan",
    "reksa dana": "reksa dana reksadana syariah investasi",
    "reksadana": "reksa dana reksadana syariah investasi",
    "tabungan": "tabungan syariah mudharabah wadiah",
    "deposito": "deposito syariah berjangka mudharabah",
    "vaksin": "imunisasi vaksinasi vaksin halal",
    "imunisasi": "imunisasi vaksinasi vaksin halal",
    "makanan halal": "standarisasi fatwa halal produk makanan minuman",
    "sertifikasi halal": "standarisasi fatwa halal produk",
    "wabah": "wabah covid pandemi ibadah rukhshah",
    "pandemi": "wabah covid pandemi ibadah rukhshah",
}


def normalize_text(text: str, expand_synonyms: bool = False) -> str:
    """Normalisasi teks ke huruf kecil, rapikan transliterasi, dan opsional ekspansi sinonim domain."""
    cleaned = text.lower().strip()
    cleaned = cleaned.replace("’", "'").replace("‘", "'").replace("`", "'")

    # Normalisasi transliterasi & variasi ejaan dasar
    basic_replacements = [
        ("syar'i", "syari"),
        ("syari'ah", "syariah"),
        ("wadi'ah", "wadiah"),
        ("ju'alah", "jualah"),
        ("tabarru'", "tabarru"),
        ("ta'zir", "tazir"),
        ("fa'idah", "faidah"),
        ("al-bai'", "albai"),
        ("mabi'", "mabi"),
        ("sil'ah", "silah"),
        ("hoax", "hoaks"),
        ("e-money", "emoney"),
        ("e-wallet", "ewallet"),
        ("e-commerce", "ecommerce"),
        ("pre-order", "preorder"),
        ("pay later", "paylater"),
    ]
    for src, dst in basic_replacements:
        cleaned = cleaned.replace(src, dst)

    if expand_synonyms:
        additions: List[str] = []
        for phrase, expanded in TRANSLITERATION_MAP.items():
            if re.search(rf"\b{re.escape(phrase)}\b", cleaned):
                additions.append(expanded)
        if additions:
            cleaned = cleaned + " " + " ".join(additions)

    cleaned = re.sub(r"[^a-z0-9\s]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def tokenize(text: str, remove_stopwords: bool = True, expand_synonyms: bool = False) -> List[str]:
    """Memecah teks menjadi token kata bersih."""
    norm = normalize_text(text, expand_synonyms=expand_synonyms)
    tokens = [tok for tok in norm.split() if len(tok) >= 2]
    if remove_stopwords:
        filtered = [tok for tok in tokens if tok not in INDONESIAN_STOPWORDS]
        return filtered if filtered else tokens
    return tokens


def extract_features(text: str, expand_synonyms: bool = False) -> List[str]:
    """Ekstraksi fitur gabungan: unigram kata + bigram kata + char 4-gram (untuk morfologi imbuhan Indonesia)."""
    tokens = tokenize(text, remove_stopwords=True, expand_synonyms=expand_synonyms)
    features: List[str] = []

    # 1. Word unigrams (bobot utama)
    features.extend(tokens)

    # 2. Word bigrams (menangkap frasa fikih seperti 'uang elektronik', 'harta haram', 'media sosial')
    for i in range(len(tokens) - 1):
        features.append(f"{tokens[i]}_{tokens[i + 1]}")

    # 3. Character 4-grams untuk kata panjang (membantu variasi imbuhan Indonesia: sebar/menyebarkan/penyebaran)
    for tok in tokens:
        if len(tok) >= 5:
            padded = f"^{tok}$"
            for i in range(len(padded) - 3):
                features.append(f"c:{padded[i:i + 4]}")

    return features
