import sys; sys.argv=['x','/mnt/project-files/washer']; exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'svc_access.py')).read())
R0=TB+['rear_panel']; st=mgr([n for n in J if n not in R0])
for s in ('scr_tub_s198','scr_tub_s402'):
    p=SC[s]['p']; c=trimesh.creation.cylinder(4,segment=[[p[0],299,p[2]],[p[0],650,p[2]]]); print(s,sorted(st.in_collision_single(c,return_names=True)[1]))
# 벨트: 풀리 바깥으로 벗길 자리 (풀리 뒤끝 ~ 뒤판 자리), 안쪽 손가락 자리
print('풀리 뒤 여유',599-570, '뒤판 안쪽까지',598.6-570)
print('히터·앞판 없이 펌프 거름망 둘레', bb('pump'))
