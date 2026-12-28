"""요 모멘트가 0이 되는 간격 기울기(slope)를 앞쪽 짧은 회로 수별로 찾음"""
import sys,json,io,contextlib
from warm_r4 import *
def dry(**k):
    q=dict(P);q.update(k,dry=1)
    with contextlib.redirect_stdout(io.StringIO()): return solve(q,'dry')
base=json.loads(sys.argv[1])
for tr in(0,-.14,-.28):
    a=dry(**base,trim=(0,)*7+(tr,),slope=0.);b=dry(**base,trim=(0,)*7+(tr,),slope=-.05);s=-a['Mres']*-.05/(b['Mres']-a['Mres']);print('앞 1 m 감소',tr,'slope0 남는 요 모멘트 %.2f MN m, 맞는 slope %.4f'%(a['Mres'],s),'F',round(a['F'],2),'kg',round(a['kg']))
