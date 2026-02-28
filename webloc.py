import streamlit as st
import pandas as pd
import re
from datetime import datetime
import streamlit.components.v1 as components
import io
import unicodedata

st.set_page_config(page_title="Minimal 3D Text Filter • Heartbreak", page_icon="🖤", layout="wide")

# ================== STATE ==================
if "uploader_id" not in st.session_state:
    st.session_state.uploader_id = 0
if "raw_bytes" not in st.session_state:
    st.session_state.raw_bytes = None
if "raw_name" not in st.session_state:
    st.session_state.raw_name = None
if "df" not in st.session_state:
    st.session_state.df = None
if "filtered" not in st.session_state:
    st.session_state.filtered = None

def reset_all():
    for k in ["raw_bytes", "raw_name", "df", "filtered"]:
        if k in st.session_state:
            del st.session_state[k]
    st.session_state.uploader_id += 1
    st.rerun()

# ================== UI CSS v15.5 – TÍM ĐEN BUỒN + PHÁT QUANG TỐI + TRÁI TIM TAN VỠ ==================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

:root{
  --bg:#0a0a12;
  --panel1: rgba(20,15,35,0.75);
  --panel2: rgba(15,10,28,0.65);
  --border: rgba(139,92,246,0.22);
  --neon-purple: 0 0 25px rgba(139,92,246,0.55), 0 0 48px rgba(109,40,217,0.35), 0 0 75px rgba(75,25,150,0.18);
  --neon-black: 0 0 35px rgba(0,0,0,0.85);
  --shadowA: 0 25px 70px rgba(0,0,0,0.92);
  --radius: 18px;
}

.stApp{
  background: 
    radial-gradient(1300px 700px at 20% 15%, rgba(139,92,246,0.06), transparent 65%),
    radial-gradient(1100px 580px at 82% 22%, rgba(109,40,217,0.04), transparent 70%),
    linear-gradient(180deg, rgba(10,10,18,0.95), #0a0a12),
    var(--bg);
  color: rgba(245,240,255,0.92);
  font-family: Inter, system-ui, sans-serif;
}

.title{ 
  font-size: 2.22rem; 
  font-weight: 800; 
  letter-spacing: -0.03em;
  text-shadow: var(--neon-purple), var(--neon-black), 0 0 90px rgba(75,25,150,0.25);
  animation: neonSad 4.2s ease-in-out infinite alternate;
}

@keyframes neonSad {
  from { text-shadow: 0 0 20px rgba(139,92,246,0.45), 0 0 40px rgba(109,40,217,0.25); }
  to   { text-shadow: 0 0 32px rgba(139,92,246,0.75), 0 0 65px rgba(109,40,217,0.45), 0 0 95px rgba(75,25,150,0.3); }
}

.panel, .result{
  background: linear-gradient(180deg, var(--panel1), var(--panel2));
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadowA), var(--neon-purple), var(--neon-black), inset 0 3px 0 rgba(255,255,255,0.06);
  padding: 20px 20px 16px;
  transition: all 0.25s ease;
}
.panel:hover, .result:hover{
  border-color: rgba(139,92,246,0.45);
  box-shadow: 0 32px 85px rgba(0,0,0,0.95), 0 0 72px rgba(139,92,246,0.65), var(--neon-black);
}

/* SLIDER TÍM ĐEN PHÁT QUANG BUỒN */
div[data-baseweb="slider"] div[role="track"]{
  background: linear-gradient(to right, #2a1b4d, #6b21a8, #a855f7) !important;
  box-shadow: 0 0 18px rgba(139,92,246,0.6), inset 0 3px 8px rgba(0,0,0,0.7) !important;
  height: 7px !important;
}
div[data-baseweb="slider"] div[role="slider"]{
  background: #e0bbff !important;
  border: 3px solid #7c3aed !important;
  box-shadow: 0 0 22px #a855f7, 0 0 45px #6b21a8, inset 0 4px 8px rgba(255,255,255,0.85) !important;
}
div[data-baseweb="slider"] div[role="slider"]:hover{
  box-shadow: 0 0 30px #c084fc, 0 0 60px #6b21a8 !important;
  transform: scale(1.15);
}

/* Number input + Select tím đen */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div{
  background: rgba(20,15,35,0.8) !important;
  border: 1px solid rgba(139,92,246,0.3) !important;
  box-shadow: inset 0 4px 12px rgba(0,0,0,0.75), 0 0 18px rgba(139,92,246,0.2) !important;
}
div[data-baseweb="input"] > div:focus-within,
div[data-baseweb="select"] > div:focus-within{
  border-color: #a855f7 !important;
  box-shadow: 0 0 40px rgba(139,92,246,0.7), inset 0 4px 12px rgba(0,0,0,0.75) !important;
}

/* Range glow tím đen */
.range-glow{
  background: rgba(20,15,35,0.75);
  border: 1px solid rgba(139,92,246,0.25);
  box-shadow: 0 22px 60px rgba(0,0,0,0.9), 0 0 50px rgba(109,40,217,0.25), inset 0 2px 0 rgba(255,255,255,0.05);
}

/* Buttons tím đen 3D */
.stButton > button, .stDownloadButton > button{
  background: linear-gradient(180deg, rgba(139,92,246,0.18), rgba(109,40,217,0.12)) !important;
  border: 1px solid #7c3aed !important;
  box-shadow: 0 12px 0 rgba(0,0,0,0.7), 0 0 40px rgba(139,92,246,0.45), inset 0 2px 0 rgba(255,255,255,0.15) !important;
  transform: translateY(-4px);
  transition: all 0.2s cubic-bezier(0.23,1,0.32,1);
}
.stButton > button:hover, .stDownloadButton > button:hover{
  box-shadow: 0 16px 0 rgba(0,0,0,0.75), 0 0 65px rgba(167,139,250,0.8) !important;
  transform: translateY(-7px);
}
.stButton > button:active{
  transform: translateY(5px);
  box-shadow: 0 4px 0 rgba(0,0,0,0.8), inset 0 -15px 25px rgba(0,0,0,0.6) !important;
}

/* Result box buồn hơn */
.result{
  background: linear-gradient(180deg, rgba(20,15,35,0.85), rgba(15,10,28,0.75));
  border-left: 4px solid #6b21a8;
}
</style>
""", unsafe_allow_html=True)

# ================== HEARTBREAK – TRÁI TIM TAN VỠ MẠNH HƠN (tím đen) ==================
st.markdown("""
<style>
#heart-overlay{ position: fixed; inset: 0; pointer-events: none; z-index: 999999; overflow: hidden; }

.heart{
  position:absolute;
  opacity:0;
  font-size: 28px;
  filter: drop-shadow(0 12px 20px rgba(0,0,0,0.9)) drop-shadow(0 0 15px rgba(139,92,246,0.6));
  animation: fall 2.1s ease-in forwards;
}
.heart::after{ content:"💔"; color:#c4b5fd; }

.shard{
  position:absolute;
  width:6px; height:6px;
  border-radius:2px;
  background: linear-gradient(#c4b5fd, #7c3aed);
  opacity:0;
  animation: pop 1.1s ease-out forwards;
}
@keyframes fall{
  0%{ opacity:0; transform: translateY(-30px) rotate(var(--r0)) scale(0.9); }
  15%{ opacity:0.95; }
  85%{ opacity:0.75; }
  100%{ opacity:0; transform: translateY(620px) rotate(var(--r1)) scale(1.15); }
}
@keyframes pop{
  0%{ opacity:0; transform: translate(0,0) scale(0.6); }
  25%{ opacity:0.9; }
  100%{ opacity:0; transform: translate(var(--dx), var(--dy)) scale(1.3); }
}
</style>

<div id="heart-overlay"></div>

<script>
(function(){
  function rand(min,max){ return Math.random()*(max-min)+min; }
  window.spawnBrokenHeart = function(count){
    const overlay = document.getElementById("heart-overlay");
    if(!overlay) return;
    for(let i=0;i<count;i++){
      const left = rand(8, 92);
      const top  = rand(5, 18);
      const h = document.createElement("div");
      h.className = "heart";
      h.style.left = left + "vw";
      h.style.top  = top + "vh";
      h.style.fontSize = rand(22, 34) + "px";
      h.style.setProperty("--r0", rand(-22, -4) + "deg");
      h.style.setProperty("--r1", rand(8, 26) + "deg");
      overlay.appendChild(h);

      for(let k=0;k<7;k++){
        const s = document.createElement("div");
        s.className = "shard";
        s.style.left = `calc(${left}vw + ${rand(-12,12)}px)`;
        s.style.top  = `calc(${top}vh + ${rand(-10,10)}px)`;
        s.style.setProperty("--dx", rand(-75,75)+"px");
        s.style.setProperty("--dy", rand(-35,85)+"px");
        overlay.appendChild(s);
        setTimeout(()=>s.remove(), 1250);
      }
      setTimeout(()=>h.remove(), 2250);
    }
  }
})();
</script>
""", unsafe_allow_html=True)

def heartbreak(count=3):  # tăng số trái tim khi click
    components.html(f"""
    <script>
      if (window.spawnBrokenHeart) window.spawnBrokenHeart({count});
    </script>
    """, height=0, width=0)

# ================== HEADER BUỒN ==================
st.markdown('<div class="title">Minimal 3D Text Filter</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle" style="color:#c4b5fd;opacity:0.85;">Web Lọc Acc Liên Quân💔</div>', unsafe_allow_html=True)

# ================== PARSER v15.4 (đã fix lỗi) ==================
# (giữ nguyên phần parser từ tin nhắn trước – to_int đã an toàn)

def strip_diacritics(s: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))

def normalize_key(k: str) -> str:
    k = strip_diacritics(k).upper().strip()
    k = k.replace("Đ", "D").replace(" ", "_")
    return k.lower()

KV_RE = re.compile(r"^\s*([^:|]+?)\s*[:|]\s*(.+?)\s*$")

def to_int(x):
    if x is None: return None
    try:
        s = str(x).strip()
        if not s: return None
        s = strip_diacritics(s)
        s = s.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
        s = s.translate(str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789"))
        s = s.replace(",", "").replace(".", "").replace(" ", "")
        digits = "".join(ch for ch in s if ch.isdigit())
        return int(digits) if digits else None
    except:
        return None

def normalize_yesno(v: str):
    s = strip_diacritics(str(v)).upper()
    if any(x in s for x in ["YES", "TRUE", "CO", "1"]): return "Có"
    if any(x in s for x in ["NO", "FALSE", "KHONG", "0"]): return "Không"
    return None

def clean_trang_thai(v: str) -> str:
    s = strip_diacritics(str(v)).upper()
    if "FULL" in s: return "ACC FULL"
    if "DINH FB" in s or "DÍNH FB" in str(v).upper(): return "ACC DÍNH FB"
    if "DINH MAIL" in s: return "ACC DÍNH MAIL"
    if "MOI SO" in s or "DÍNH MỖI SỐ" in str(v).upper(): return "ACC DÍNH MỖI SỐ"
    if "LOI PASS" in s or "SAI PASS" in s: return "ACC TRẮNG LỖI PASS"
    if "TRANG" in s and ("THONG TIN" in s or "INFO" in s): return "ACC TRẮNG THÔNG TIN"
    if "TRANG" in s: return "ACC TRẮNG"
    return str(v).strip().upper()

def parse_line(line: str):
    line = line.strip()
    if not line: return None

    line_clean = re.sub(r'^🔑\s*', '', line).strip()
    tk = "N/A"
    mk = "N/A"
    original_line = line

    match = re.match(r'^(.*?)([:|])(.*?)\s*\|\s*(.+)$', line_clean)
    if match:
        p_tk = match.group(1).strip()
        p_mk = match.group(3).strip()
        if len(p_tk) >= 3 and (len(p_mk) >= 3 or '@' in p_tk or '@' in p_mk):
            tk = p_tk
            mk = p_mk
            line_for_parse = match.group(4).strip()
        else:
            line_for_parse = line_clean
    else:
        line_for_parse = line_clean

    rec = {"full_text": original_line}

    parts = [p.strip() for p in re.split(r"\s*\|\s*", line_for_parse) if p.strip()]
    for part in parts:
        m = KV_RE.match(part)
        if not m: continue
        k_raw, v_raw = m.group(1), m.group(2)
        k = normalize_key(k_raw)
        v = v_raw.strip()

        if "[" in v and "]" in v:
            main = v.split("[", 1)[0].strip()
            inside = v.split("[", 1)[1].split("]", 1)[0]
            items = [i.strip() for i in re.split(r",\s*", inside) if i.strip()]
            rec[k] = main
            rec[f"{k}_list"] = items
            n = to_int(main)
            if n is not None: rec[f"{k}_count"] = n
        else:
            rec[k] = v
            n = to_int(v)
            if n is not None: rec[f"{k}_num"] = n

    for alias in ["so", "qh", "level", "skin"]:
        if alias in rec:
            n = to_int(rec[alias])
            if n is not None: rec[f"{alias}_num"] = n

    for k in ["ss", "sss", "anime", "other"]:
        if f"{k}_count" not in rec and k in rec:
            n = to_int(rec[k])
            if n is not None: rec[f"{k}_count"] = n

    if "trang_thai" in rec:
        rec["trang_thai_clean"] = clean_trang_thai(rec["trang_thai"])

    if "rank" in rec:
        rec["rank_clean"] = re.sub(r"\s*\[\d+.*?\]", "", str(rec["rank"])).strip()

    if "ban" in rec:
        yn = normalize_yesno(rec["ban"])
        if yn is not None: rec["ban_status"] = yn

    for ckey in ["cccd", "cmnd", "cmt"]:
        if ckey in rec:
            yn = normalize_yesno(rec[ckey])
            if yn is not None:
                rec["cccd_status"] = yn
                break

    if tk == "N/A" and "name" in rec:
        tk = str(rec["name"]).strip()

    tk_keys = ["tk", "taikhoan", "tai_khoan", "username", "user"]
    mk_keys = ["mk", "matkhau", "mat_khau", "password", "pass"]
    if tk == "N/A":
        tk = next((str(rec.get(k, "")).strip() for k in tk_keys if str(rec.get(k, "")).strip()), "N/A")
    if mk == "N/A":
        mk = next((str(rec.get(k, "")).strip() for k in mk_keys if str(rec.get(k, "")).strip()), "N/A")

    rec["tk_mk"] = f"{tk}:{mk}" if tk != "N/A" or mk != "N/A" else "N/A:N/A"

    return rec

def parse_big_streaming(file_bytes: bytes, max_rows: int | None = None) -> pd.DataFrame:
    total = len(file_bytes)
    bio = io.BytesIO(file_bytes)
    wrapper = io.TextIOWrapper(bio, encoding="utf-8", errors="ignore", newline="")

    prog = st.progress(0)
    status = st.empty()

    recs = []
    lines_seen = 0
    last_update = 0

    while True:
        line = wrapper.readline()
        if not line: break

        lines_seen += 1
        r = parse_line(line)
        if r:
            recs.append(r)

        pos = bio.tell()
        if pos - last_update >= 1_000_000 or lines_seen % 5000 == 0:
            last_update = pos
            prog.progress(min(0.99, pos / max(1, total)))
            status.write(f"Parsing… {pos/1024/1024:.1f}/{total/1024/1024:.1f} MB • lines: {lines_seen:,} • valid: {len(recs):,}")

        if max_rows is not None and len(recs) >= max_rows:
            status.warning(f"Đã đạt giới hạn {max_rows:,} dòng.")
            break

    prog.progress(1.0)
    status.write(f"✅ Done • valid: {len(recs):,} • lines read: {lines_seen:,}")
    return pd.DataFrame(recs)

# ================== TABS ==================
tab_up, tab_filter = st.tabs(["① Upload & Parse", "② Filter & Export"])

with tab_up:
    # (giữ nguyên phần upload như cũ)
    c1, c2 = st.columns([0.7, 0.3], gap="large")
    with c1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("### Upload")
        up_key = f"uploader_{st.session_state.uploader_id}"
        up = st.file_uploader("Chọn .txt/.log/.csv", type=["txt", "log", "csv"], key=up_key)
        if up is not None:
            st.session_state.raw_bytes = up.getvalue()
            st.session_state.raw_name = up.name
            st.success(f"✅ File: {up.name} • {len(st.session_state.raw_bytes)/1024/1024:.1f} MB")

        st.markdown("<div class='hr'></div>", unsafe_allow_html=True)
        cap = st.checkbox("Giới hạn parse để đỡ đầy RAM", value=True)
        max_rows = st.number_input("Giới hạn dòng hợp lệ", 50_000, 2_000_000, 300_000, step=50_000) if cap else None

        st.markdown("<div class='hr'></div>", unsafe_allow_html=True)
        colA, colB = st.columns([0.65, 0.35], gap="small")
        with colA:
            parse_btn = st.button("⚡ Parse", use_container_width=True, disabled=st.session_state.raw_bytes is None)
        with colB:
            st.button("🧹 Reset", use_container_width=True, on_click=reset_all)

        if parse_btn:
            heartbreak(4)
            with st.spinner("Parsing (streaming)…"):
                st.session_state.df = parse_big_streaming(st.session_state.raw_bytes, max_rows=max_rows)
                st.session_state.filtered = None

        if st.session_state.df is not None and not st.session_state.df.empty:
            st.markdown("<div class='hr'></div>", unsafe_allow_html=True)
            st.markdown("### Preview")
            st.dataframe(st.session_state.df[["full_text"]].head(10), use_container_width=True, height=260)
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("### Status")
        if st.session_state.raw_bytes is None:
            st.markdown("<span class='badge'>No file</span>", unsafe_allow_html=True)
        else:
            st.markdown("<span class='badge'>File loaded</span>", unsafe_allow_html=True)
            st.write(f"Name: {st.session_state.raw_name}")
            st.write(f"Size: {len(st.session_state.raw_bytes)/1024/1024:.1f} MB")
        if st.session_state.df is None:
            st.write("Parsed: 0")
        else:
            st.write(f"Parsed: {len(st.session_state.df):,}")
            st.write(f"Fields: {len(st.session_state.df.columns):,}")
        st.markdown('</div>', unsafe_allow_html=True)

with tab_filter:
    if st.session_state.df is None or st.session_state.df.empty:
        st.warning("Chưa parse dữ liệu. Qua tab ①.")
    else:
        df = st.session_state.df.copy()
        left, right = st.columns([0.42, 0.58], gap="large")

        with left:
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            st.markdown("### Filters")
            # (các filter giữ nguyên, chỉ CSS thay đổi)
            ss = st.number_input("SS (>=", 0, 999, 0)
            sss = st.number_input("SSS (>=", 0, 999, 0)
            anime = st.number_input("Anime (>=", 0, 999, 0)
            other = st.number_input("Other (>=", 0, 999, 0)

            st.markdown("<div class='hr'></div>", unsafe_allow_html=True)
            skin_min = st.number_input("Skin (>=", 0, 99999, 0)

            mode = st.radio("Level", ["Không lọc", "Cố định", "Khoảng (min-max)"], horizontal=True)
            level_fixed = st.number_input("Level =", 0, 36, 0) if mode == "Cố định" else 0
            level_min, level_max = (st.slider("Level min-max", 0, 36, (0, 36)) if mode == "Khoảng (min-max)" else (0, 36))

            st.markdown("<div class='hr'></div>", unsafe_allow_html=True)

            MAX_SO = 100_000
            MAX_QH = 100_000
            st.markdown("<div class='range-glow'>", unsafe_allow_html=True)
            st.markdown("**Sò (min / max)**")
            cso1, cso2 = st.columns(2, gap="small")
            with cso1: so_min_in = st.number_input("Sò min", 0, MAX_SO, 0, step=100)
            with cso2: so_max_in = st.number_input("Sò max", 0, MAX_SO, MAX_SO, step=100)
            if so_min_in > so_max_in: so_min_in, so_max_in = so_max_in, so_min_in
            so_min, so_max = st.slider("Sò min-max (kéo)", 0, MAX_SO, (int(so_min_in), int(so_max_in)), step=100)
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
            st.markdown("<div class='range-glow'>", unsafe_allow_html=True)
            st.markdown("**QH (min / max)**")
            cqh1, cqh2 = st.columns(2, gap="small")
            with cqh1: qh_min_in = st.number_input("QH min", 0, MAX_QH, 0, step=100)
            with cqh2: qh_max_in = st.number_input("QH max", 0, MAX_QH, MAX_QH, step=100)
            if qh_min_in > qh_max_in: qh_min_in, qh_max_in = qh_max_in, qh_min_in
            qh_min, qh_max = st.slider("QH min-max (kéo)", 0, MAX_QH, (int(qh_min_in), int(qh_max_in)), step=100)
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<div class='hr'></div>", unsafe_allow_html=True)
            keyword = st.text_input("Keyword (list/full_text)", "", placeholder="VD: Tề Thiên Rau Má...")
            rank_list = ["Tất cả"] + (sorted(df["rank_clean"].dropna().unique()) if "rank_clean" in df.columns else [])
            rank_f = st.selectbox("Rank", rank_list)

            must_states = ["ACC FULL","ACC TRẮNG LỖI PASS","ACC DÍNH MỖI SỐ","ACC MỖI SỐ","ACC DÍNH MAIL","ACC TRẮNG THÔNG TIN","ACC DÍNH FB","ACC TRẮNG"]
            found_states = sorted(df["trang_thai_clean"].dropna().unique()) if "trang_thai_clean" in df.columns else []
            state_options = ["Tất cả"] + sorted(set(found_states + must_states))
            state_f = st.selectbox("Tình trạng", state_options)

            ban_options = ["Tất cả"] + (sorted(df["ban_status"].dropna().unique()) if "ban_status" in df.columns else ["Có", "Không"])
            ban_f = st.selectbox("Bị ban", ban_options)

            st.markdown("<div class='hr'></div>", unsafe_allow_html=True)
            cccd_options = ["Tất cả"] + (sorted(df["cccd_status"].dropna().unique()) if "cccd_status" in df.columns else ["Có", "Không"])
            cccd_f = st.selectbox("CCCD / CMND", cccd_options)

            st.markdown("<div class='hr'></div>", unsafe_allow_html=True)
            colB1, colB2 = st.columns([0.72, 0.28], gap="small")
            with colB1:
                apply = st.button("Apply filter", use_container_width=True)
            with colB2:
                break_btn = st.button("💔", use_container_width=True)

            st.markdown('</div>', unsafe_allow_html=True)

        with right:
            st.markdown('<div class="result scanline">', unsafe_allow_html=True)

            if break_btn or apply:   # click bất kỳ nút nào cũng rơi tim
                heartbreak(5)

            if apply:
                # (phần logic filter giữ nguyên)
                mask = pd.Series(True, index=df.index)
                if ss > 0 and "ss_count" in df.columns: mask &= df["ss_count"].fillna(0) >= ss
                if sss > 0 and "sss_count" in df.columns: mask &= df["sss_count"].fillna(0) >= sss
                if anime > 0 and "anime_count" in df.columns: mask &= df["anime_count"].fillna(0) >= anime
                if other > 0 and "other_count" in df.columns: mask &= df["other_count"].fillna(0) >= other
                if skin_min > 0 and "skin_num" in df.columns: mask &= df["skin_num"].fillna(0) >= skin_min

                if mode == "Cố định" and "level_num" in df.columns:
                    mask &= df["level_num"].fillna(-1) == level_fixed
                elif mode == "Khoảng (min-max)" and "level_num" in df.columns:
                    mask &= df["level_num"].fillna(-1).between(level_min, level_max)

                if "so_num" in df.columns: mask &= df["so_num"].fillna(0).between(so_min, so_max)
                if "qh_num" in df.columns: mask &= df["qh_num"].fillna(0).between(qh_min, qh_max)

                if keyword.strip():
                    kw = keyword.strip().lower()
                    list_cols = [c for c in df.columns if c.endswith("_list")]
                    if list_cols:
                        def row_has_kw(r):
                            for c in list_cols:
                                v = r.get(c)
                                if isinstance(v, list) and any(kw in str(x).lower() for x in v):
                                    return True
                            return False
                        mask &= df.apply(row_has_kw, axis=1)
                    else:
                        mask &= df["full_text"].astype(str).str.lower().str.contains(kw, na=False)

                if rank_f != "Tất cả" and "rank_clean" in df.columns: mask &= df["rank_clean"] == rank_f
                if state_f != "Tất cả" and "trang_thai_clean" in df.columns: mask &= df["trang_thai_clean"].astype(str).str.upper() == state_f.upper()
                if ban_f != "Tất cả" and "ban_status" in df.columns: mask &= df["ban_status"] == ban_f
                if cccd_f != "Tất cả" and "cccd_status" in df.columns: mask &= df["cccd_status"] == cccd_f

                st.session_state.filtered = df[mask].copy()

            filtered = st.session_state.filtered if st.session_state.filtered is not None else pd.DataFrame()
            st.markdown(f"### Results  <span class='badge'>{len(filtered):,} hits</span>", unsafe_allow_html=True)

            if not filtered.empty:
                preview_lines = []
                for _, row in filtered.head(150).iterrows():
                    tk_mk = row.get("tk_mk", "N/A:N/A")
                    preview_lines.append(f"🔑 {tk_mk}")
                    preview_lines.append(row.get("full_text", ""))
                    preview_lines.append("─" * 80)
                preview = "\n".join(preview_lines)

                st.text_area("", preview, height=520, label_visibility="collapsed")

                download_lines = [f"{row.get('tk_mk', 'N/A:N/A')} | {row.get('full_text', '')}" for _, row in filtered.iterrows()]
                st.download_button(
                    "📥 Download filtered.txt (có tk:mk)",
                    "\n".join(download_lines),
                    file_name=f"filtered_{datetime.now().strftime('%H%M%S')}.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            else:
                st.info("Bấm Apply filter để lọc.")

            st.markdown("</div>", unsafe_allow_html=True)

st.caption("🖤 v15.5")  