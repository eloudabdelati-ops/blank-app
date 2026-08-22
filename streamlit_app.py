import streamlit as st
import requests

st.set_page_config(page_title="توقعات كرة القدم", page_icon="⚽", layout="centered")

st.title("⚽ تطبيق التحليل والتوقعات الرياضية")
st.write("اختر المباراة مباشرة من القائمة للحصول على التوقعات الدقيقة.")

API_KEY = "5df67ccddf04ef4fc5ba2f7320fe864"
HEADERS = {"x-apisports-key": API_KEY}

# جلب المباريات المتاحة حالياً فـ السيرفر
@st.cache_data(ttl=3600)
def get_live_or_today_fixtures():
    # جلب المباريات المباشرة أو المبرمجة
    url = "https://v3.football.api-sports.io/fixtures?live=all"
    res = requests.get(url, headers=HEADERS).json()
    
    # إذا لم تكن هناك مباريات مباشرة، يجلب مباريات اليوم
    if not res.get('response'):
        url = "https://v3.football.api-sports.io/fixtures?next=20"
        res = requests.get(url, headers=HEADERS).json()
        
    return res.get('response', [])

fixtures_data = get_live_or_today_fixtures()

if fixtures_data:
    # إنشاء قائمة بالمباريات مع الـ ID الخاص بها
    match_options = {}
    for item in fixtures_data:
        home = item['teams']['home']['name']
        away = item['teams']['away']['name']
        league = item['league']['name']
        f_id = item['fixture']['id']
        match_options[f"{home} vs {away} ({league}) [ID: {f_id}]"] = f_id
        
    selected_match_str = st.selectbox("🎯 اختر مباراة من المباريات المتاحة حالياً:", list(match_options.keys()))
    selected_id = match_options[selected_match_str]
    
    if st.button("تحليل المباراة المختارة 🚀"):
        pred_url = f"https://v3.football.api-sports.io/predictions?fixture={selected_id}"
        with st.spinner("جاري جلب التحليل والتوقعات..."):
            res_pred = requests.get(pred_url, headers=HEADERS).json()
            
            if res_pred.get('response'):
                data = res_pred['response'][0]
                percent = data['predictions']['percent']
                advice = data['predictions']['advice']
                winner = data['predictions']['winner']['name']
                
                st.success("تم جلب التحليل بنجاح!")
                col1, col2, col3 = st.columns(3)
                col1.metric("فوز المستضيف 🏠", percent.get('home', 'N/A'))
                col2.metric("التعادل 🤝", percent.get('draw', 'N/A'))
                col3.metric("فوز الضيف ✈️", percent.get('away', 'N/A'))
                
                st.markdown("---")
                st.write(f"🏆 **الفريق المرجح:** {winner}")
                st.info(f"💡 **نصيحة التحليل:** {advice}")
            else:
                st.error("السيرفر لم يوفر توقعات لهذه المباراة المحددة بعد.")
else:
    st.warning("تعذر جلب المباريات، قد تكون وصلت للحد الأقصى للطلبات اليومية (100 طلب).")
