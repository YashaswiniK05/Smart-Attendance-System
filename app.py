import streamlit as st
import pandas as pd
import subprocess
from pathlib import Path
from datetime import date
from threading import Lock

st.set_page_config(page_title='Smart Attendance System', page_icon='📚', layout='wide')
ROOT = Path(__file__).resolve().parents[1]
JAVA = ROOT / 'java'
BUILD = ROOT / 'build'
DATA = ROOT / 'data'
@st.cache_resource
def backend():
    BUILD.mkdir(exist_ok=True)
    subprocess.run(['javac', '-encoding', 'UTF-8', '-d', str(BUILD), str(JAVA/'Main.java')], check=True, capture_output=True, text=True)
    return Lock()

def call(*args):
    with backend():
        p = subprocess.run(['java', '-Dfile.encoding=UTF-8', '-cp', str(BUILD), 'Main', str(DATA), *map(str,args)], capture_output=True, encoding='utf-8', timeout=20)
    if p.returncode: raise ValueError(p.stderr.strip() or 'Java backend error')
    return p.stdout

def table(command, columns):
    return pd.DataFrame([line.split('\t') for line in call(command).splitlines() if line], columns=columns)

st.title('📚 Smart Attendance System')
st.caption('Student management portal · Java OOPS + Streamlit')
page = st.sidebar.radio('Navigation', ['Dashboard','Add Student','View Students','Mark Attendance','Attendance Records','Reports'])
st.sidebar.caption('Java backend • Local project')
try:
    students = table('students',['Student ID','Name','Department'])
    records = table('records',['Student ID','Date','Status'])
except Exception as e:
    st.error(f'Backend unavailable: {e}. Check that Java JDK is installed and on PATH.')
    st.stop()
history = records.merge(students,on='Student ID',how='left')
if 'notice' in st.session_state: st.success(st.session_state.pop('notice'))
if page == 'Dashboard':
    today = history[history.Date == str(date.today())]
    present = int((today.Status=='Present').sum()); absent = int((today.Status=='Absent').sum())
    for c,label,value in zip(st.columns(4),['Students','Present today','Absent today','Unmarked today'],[len(students),present,absent,len(students)-present-absent]): c.metric(label,value)
    st.metric('Attendance rate among marked students',f'{100*present/(present+absent):.1f}%' if present+absent else 'Not marked')
    st.subheader("Today's attendance")
    st.dataframe(today,hide_index=True,use_container_width=True)
elif page == 'Add Student':
    with st.form('add',clear_on_submit=True):
        sid=st.text_input('Student ID / SRN'); name=st.text_input('Student name'); dept=st.selectbox('Department',['CSE','ISE','ECE','EEE','Mechanical','Civil','Other'])
        if st.form_submit_button('Register student'):
            try:
                call('add',sid,name,dept); st.session_state.notice='Student registered successfully'; st.rerun()
            except Exception as e: st.error(str(e))
elif page == 'View Students':
    q=st.text_input('Search by name or SRN')
    st.dataframe(students[students.Name.str.contains(q,case=False,regex=False)|students['Student ID'].str.contains(q,case=False,regex=False)],hide_index=True,use_container_width=True)
elif page == 'Mark Attendance':
    if students.empty: st.info('Register students first.')
    else:
        names=dict(zip(students['Student ID'],students.Name))
        with st.form('mark'):
            sid=st.selectbox('Student',list(names),format_func=lambda x:f'{x} — {names[x]}'); day=st.date_input('Date',max_value=date.today()); status=st.radio('Status',['Present','Absent'],horizontal=True)
            if st.form_submit_button('Save attendance'):
                try:
                    call('mark',sid,day,status); st.session_state.notice='Attendance saved'; st.rerun()
                except Exception as e: st.error(str(e))
elif page == 'Attendance Records':
    only=st.checkbox('Filter by date'); day=st.date_input('Date') if only else None
    st.dataframe(history[history.Date==str(day)] if only else history,hide_index=True,use_container_width=True)
else:
    report=students.copy()
    counts=records.groupby('Student ID').Status.value_counts().unstack(fill_value=0).reindex(columns=['Present','Absent'],fill_value=0)
    report=report.merge(counts,on='Student ID',how='left'); report[['Present','Absent']]=report[['Present','Absent']].fillna(0).astype(int)
    total=report.Present+report.Absent
    report['Attendance %']=(100*report.Present/total.where(total>0)).round(2)
    st.caption('Percentages use marked days only; blank means no records.')
    st.dataframe(report,hide_index=True,use_container_width=True)
    if not report.empty: st.bar_chart(report.set_index('Student ID')[['Present','Absent']])
    st.download_button('Download CSV report',report.to_csv(index=False).encode('utf-8'),'attendance_report.csv','text/csv')
