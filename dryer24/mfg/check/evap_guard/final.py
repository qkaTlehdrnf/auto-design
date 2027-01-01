from grid import run
A=[28,94,160,226]
for nm,E in(('PP-GF30 4500',4500),('PBT-GF30 6500',6500)):
    for b,gap,nz,b2 in((1.8,5.,5,1.6),(2.0,5.0,5,1.6)):
        d=dict(b=b,h=5.,gap=gap,nz=nz,edges='',W=250.,H=160.,fr=3.,frz=12.,b2=b2,h2=5.)
        print(nm,'살',b,'틈',gap,'가로',nz-1,'개',b2,'x5 | 가운데',run(E,**d,sup=A),'옆',run(E,**d,sup=A,at=(.08,.5)),'옆 테 8',run(E,**dict(d,fr=8.),sup=A,at=(.08,.5)))
