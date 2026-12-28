# 코스 그림 시험지: 이름 없이 7개, 크게와 실제 크기 (A4 가로 폭에 맞춰 뽑으면 그림 약 7 mm)
src=open('/mnt/project-files/dryer24/design/display_messages.py').read(); exec(src[:src.index("R=[(")])
# 한 사람은 A 나 B 한 장만 봄 (두 이불 그림을 같이 보이면 답이 새어 나감)
for V_ in 'AB':
  A=Image.new('RGB',(2480,1500),'white'); D=ImageDraw.Draw(A); fo=lambda n:ImageFont.truetype('KR.otf',n)
  D.text((120,80),'이 그림은 각각 어떤 빨래일까요? 번호 옆에 적어 주세요.',font=fo(64),fill='#1b1c1e')
  if V_=='B': COURSE=tuple(bed if q is quilt else q for q in COURSE)
  order=[3,5,0,4,1,6,2]
  def pic(k,px):
      global d
      q=Image.new('RGB',(44*S,44*S),'#0A0B0D'); d=ImageDraw.Draw(q); COURSE[k](22,22,on); return q.resize((px,px),Image.LANCZOS)
  for i,k in enumerate(order):
      x=120+i*325; D.rounded_rectangle([x,260,x+290,550],24,fill='#0A0B0D'); A.paste(pic(k,250),(x+20,280)); D.text((x+145,590),str(i+1),font=fo(56),fill='#1b1c1e',anchor='ma'); D.line([x,760,x+290,760],fill='#999',width=3)
  D.text((120,880),'실제 크기 (A4 가로에 여백 없이 뽑을 때 약 7 mm)',font=fo(44),fill='#555')
  for i,k in enumerate(order): A.paste(pic(k,86),(120+i*325,970)); D.text((120+i*325+43,1080),str(i+1),font=fo(44),fill='#1b1c1e',anchor='ma')
  A.save('/mnt/project-files/dryer24/design/img_d2/course_icon_test_'+V_+'.png',dpi=(212,212))
