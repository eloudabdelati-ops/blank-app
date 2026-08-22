import streamlit as st
import requests
from datetime import datetime

st.set_page_config(page_title="توقعات كرة القدم", page_icon="⚽", layout="centered")

st.title("⚽ تطبيق التحليل والتوقعات الرياضية")
st.write("نسب الفوز والتوقعات الدقيقة للمباريات بناءً على الإحصائيات.")

# API Key الخاص بك
API_KEY = "5df67ccddf04ef4fc5ba2f7320fe864"
HEADERS = {"x-apisports-key": API_KEY}

st.sidebar.header("🔍 البحث عن المباريات")
search_type = st.sidebar.radio("اختر طريقة البحث:", ["بواسطة رقم المباراة (Fixture ID)", "مباريات اليوم التلقائية"])

if search_type == "بواسطة رقم المباراة (Fixture ID)":
    fixture_id = st.text_input("أدخل رقم المباراة (Fixture ID):", "1035088")
    if st.button("تحليل المباراة 🚀"):
        url = f"https://v3.football.api-sports.io/predictions?fixture={fixture_id}"
        with st.spinner("جاري تحليل بيانات المباراة..."):
            res = requests.get(url, headers=HEADERS).json()
            if res.get('response'):
                data = res['response'][0]
                teams = data['teams']
                percent = data['predictions']['percent']
                advice = data['predictions']['advice']
                winner = data['predictions']['winner']['name']
                
                st.subheader(f"🏟️ {teams['home']['name']}  vs  {teams['away']['name']}")
                
                col1, col2, col3 = st.columns(3)
                col1.metric("فوز المستضيف 🏠", percent['home'])
                col2.metric("التعادل 🤝", percent['draw'])
                col3.metric("فوز الضيف ✈️", percent['away'])
                
                st.markdown("---")
                st.write(f"🏆 **الفريق المرجح:** {winner}")
                st.info(f"💡 **نصيحة التحليل:** {advice}")
            else:
                st.error("لم يتم العثور على بيانات لهذه المباراة.")

else:
    today = datetime.now().strftime('%Y-%m-%d')
    st.write(f"📅 **مباريات اليوم ({today}):**")
    url_fixtures = f"https://v3.football.api-sports.io/fixtures?date={today}"
    
    with st.spinner("جاري جلب قائمة المباريات..."):
        res = requests.get(url_fixtures, headers=HEADERS).json()
        
    if res.get('response'):
        fixtures = res['response'][:10]
        fixture_dict = {f"{f['teams']['home']['name']} vs {f['teams']['away']['name']} ({f['league']['name']})": f['fixture']['id'] for f in fixtures}
        
        selected_match = st.selectbox("اختر مباراة لتوقعها:", list(fixture_dict.keys()))
        selected_id = fixture_dict[selected_match]
        
        if st.button("توقع هذه المباراة 🎯"):
            pred_url = f"https://v3.football.api-sports.io/predictions?fixture={selected_id}"
            res_pred = requests.get(pred_url, headers=HEADERS).json()
            if res_pred.get('response'):
                data = res_pred['response'][0]
                percent = data['predictions']['percent']
                advice = data['predictions']['advice']
                
                st.success(f"تحليل مباراة: {selected_match}")
                col1, col2, col3 = st.columns(3)
                col1.metric("فوز المستضيف 🏠", percent['home'])
                col2.metric("التعادل 🤝", percent['draw'])
                col3.metric("فوز الضيف ✈️", percent['away'])
                st.info(f"💡 **التحليل المقترح:** {advice}")
    else:
        st.warning("لا توجد مباريات مسجلة اليوم أو انتهت حصة الطلبات المجانية.")

