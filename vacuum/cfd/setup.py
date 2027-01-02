"""OpenFOAM 케이스 만들기: python3 setup.py sep|fan 폴더 풍량(L/s) [rpm]"""
import sys,os
kind,d,Q=sys.argv[1],sys.argv[2],float(sys.argv[3])*1e-3; rpm=float(sys.argv[4]) if len(sys.argv)>4 else 0
H="FoamFile{version 2.0;format ascii;class %s;object %s;}\n"
def w(p,cls,t):
    os.makedirs(os.path.dirname(f'{d}/{p}'),exist_ok=True); open(f'{d}/{p}','w').write(H%(cls,os.path.basename(p))+t)
import math
def cyl(i):
    a=math.radians(30*i+25); t=math.radians(25); f=lambda l:((.039-l*math.sin(t))*math.cos(a),(.039-l*math.sin(t))*math.sin(a),.092-l*math.cos(t))
    return f(-.002)+f(.032)
mm=1e-3; sep=kind=='sep'; N=4
if sep: bb=(-.056,.160,-.056,.056,-.093,.107); h=.004; loc=(.150,.0021,.0253)
else: bb=(-.027,.027,-.027,.027,.102,.174); h=.002; loc=(.0071,.0013,.1101)
n=[round((bb[2*i+1]-bb[2*i])/h) for i in range(3)]
v=[(bb[i],bb[2+j],bb[4+k]) for k in(0,1) for i,j in((0,0),(1,0),(1,1),(0,1))]
w('system/blockMeshDict','dictionary','convertToMeters 1;\nvertices (%s);\nblocks (hex (0 1 2 3 4 5 6 7) (%d %d %d) simpleGrading (1 1 1));\nedges ();boundary (bg {type patch;faces ((0 1 2 3) (4 5 6 7) (0 1 5 4) (1 2 6 5) (2 3 7 6) (3 0 4 7));});mergePatchPairs ();'%(' '.join('(%g %g %g)'%p for p in v),*n))
reg='inlet{name inlet;} outlet{name outlet;} wall{name wall;}'+('' if sep else ' rot{name rot;}')
if sep:
    geo='cones{type searchableCylinder;point1 (0 0 0.0405);point2 (0 0 0.0965);radius 0.0525;} prim{type searchableCylinder;point1 (0 0 -0.012);point2 (0 0 0.05);radius 0.054;} duct{type searchableBox;min (0.02 -0.03 -0.002);max (0.11 0.056 0.052);}'
    lv='(2 2)'; rr='cones{mode inside;levels ((1e15 2));} prim{mode inside;levels ((1e15 2));} duct{mode inside;levels ((1e15 2));}'; rs=''
    geo+=''.join(' c%d{type searchableCylinder;point1 (%.5f %.5f %.5f);point2 (%.5f %.5f %.5f);radius .0070;}'%((i,)+cyl(i)) for i in range(12)); rr+=''.join(' c%d{mode inside;levels ((1e15 3));}'%i for i in range(12))
else:
    geo='core{type searchableCylinder;point1 (0 0 0.121);point2 (0 0 0.157);radius 0.0255;}'; lv='(3 3)'; rr='core{mode inside;levels ((1e15 2));}'; rs='rot{level (3 3);}'
w('system/snappyHexMeshDict','dictionary',f'''castellatedMesh true;snap true;addLayers false;
geometry{{fluid.stl{{type triSurfaceMesh;name f;regions{{{reg.replace("name ","name ") }}}}} {geo}}}
castellatedMeshControls{{maxLocalCells 4000000;maxGlobalCells 6000000;minRefinementCells 10;nCellsBetweenLevels {3 if sep else 2};maxLoadUnbalance .1;resolveFeatureAngle 30;allowFreeStandingZoneFaces true;features ();
refinementSurfaces{{f{{level {lv};regions{{{rs}}}}}}} refinementRegions{{{rr}}} locationInMesh ({loc[0]} {loc[1]} {loc[2]});}}
snapControls{{nSmoothPatch 3;tolerance 2;nSolveIter 50;nRelaxIter 5;nFeatureSnapIter 10;implicitFeatureSnap true;explicitFeatureSnap false;multiRegionFeatureSnap false;}}
addLayersControls{{relativeSizes true;layers{{}} expansionRatio 1;finalLayerThickness .3;minThickness .1;nGrow 0;featureAngle 60;slipFeatureAngle 30;nRelaxIter 3;nSmoothSurfaceNormals 1;nSmoothNormals 3;nSmoothThickness 10;maxFaceThicknessRatio .5;maxThicknessToMedialRatio .3;minMedianAxisAngle 90;nBufferCellsNoExtrude 0;nLayerIter 50;}}
meshQualityControls{{maxNonOrtho 65;maxBoundarySkewness 20;maxInternalSkewness 4;maxConcave 80;minVol 1e-16;minTetQuality -1e30;minArea -1;minTwist .02;minDeterminant .001;minFaceWeight .05;minVolRatio .01;minTriangleTwist -1;nSmoothScale 4;errorReduction .75;}}
mergeTolerance 1e-6;''')
if sep: w('system/topoSetDict','dictionary','actions ({name meshz;type cellSet;action new;source cylinderToCell;sourceInfo{p1 (0 0 0.002);p2 (0 0 0.038);radius 0.0345;}}{name meshz;type cellSet;action subtract;source cylinderToCell;sourceInfo{p1 (0 0 0);p2 (0 0 0.04);radius 0.0325;}}{name meshz;type cellZoneSet;action new;source setToCellZone;sourceInfo{set meshz;}});')
else: w('system/topoSetDict','dictionary','actions ({name rotz;type cellSet;action new;source cylinderToCell;sourceInfo{p1 (0 0 0.1195);p2 (0 0 0.1408);radius 0.0206;}}{name rotz;type cellZoneSet;action new;source setToCellZone;sourceInfo{set rotz;}});')
w('system/controlDict','dictionary',f'''application simpleFoam;startFrom latestTime;startTime 0;stopAt endTime;endTime {1200 if sep else 1500};deltaT 1;writeControl timeStep;writeInterval 100;purgeWrite 2;writeFormat binary;writePrecision 8;runTimeModifiable true;''')
w('system/fvSchemes','dictionary','ddtSchemes{default steadyState;}gradSchemes{default cellLimited Gauss linear 1;}divSchemes{default none;div(phi,U) bounded Gauss linearUpwind grad(U);div(phi,k) bounded Gauss upwind;div(phi,omega) bounded Gauss upwind;div((nuEff*dev2(T(grad(U))))) Gauss linear;}laplacianSchemes{default Gauss linear limited .5;}interpolationSchemes{default linear;}snGradSchemes{default limited .5;}wallDist{method meshWave;}')
w('system/fvSolution','dictionary','solvers{p{solver GAMG;smoother GaussSeidel;tolerance 1e-7;relTol .05;}"(U|k|omega)" {solver smoothSolver;smoother symGaussSeidel;tolerance 1e-8;relTol .1;}}SIMPLE{consistent yes;nNonOrthogonalCorrectors 0;}relaxationFactors{fields{p .7;}equations{U .7;k .5;omega .5;}}')
w('system/decomposeParDict','dictionary',f'numberOfSubdomains {N};method hierarchical;hierarchicalCoeffs{{n (2 2 1);delta .001;order xyz;}}')
w('constant/transportProperties','dictionary','transportModel Newtonian;nu 1.53e-5;')
w('constant/turbulenceProperties','dictionary','simulationType RAS;RAS{RASModel kOmegaSST;turbulence on;printCoeffs off;}')
if sep: w('constant/fvOptions','dictionary','mesh{type explicitPorositySource;active yes;explicitPorositySourceCoeffs{selectionMode cellZone;cellZone meshz;type DarcyForchheimer;d (2e7 2e7 2e7);f (1500 1500 1500);coordinateSystem{type cartesian;origin (0 0 0);rotation{type axesRotation;e1 (1 0 0);e2 (0 1 0);}}}}')
else: w('constant/MRFProperties','dictionary',f'rot{{cellZone rotz;active yes;nonRotatingPatches (wall);origin (0 0 0);axis (0 0 1);omega {rpm*3.14159265/30};}}')
U=Q/(3.14159*(.015**2 if sep else .01175**2)); k=1.5*(.05*U)**2
o='wall{%s}'+('' if sep else 'rot{%s}')
def fld(n,cls,dim,iv,inl,out,wal): w('0/'+n,cls,f'dimensions {dim};internalField uniform {iv};boundaryField{{inlet{{{inl}}}outlet{{{out}}}"proc.*"{{type processor;}}'+(o%((wal,)*(1 if sep else 2)))+'}')
fld('U','volVectorField','[0 1 -1 0 0 0 0]','(0 0 0)',f'type flowRateInletVelocity;volumetricFlowRate {Q};value uniform (0 0 0);','type inletOutlet;inletValue uniform (0 0 0);value uniform (0 0 0);','type noSlip;')
fld('p','volScalarField','[0 2 -2 0 0 0 0]','0','type zeroGradient;','type fixedValue;value uniform 0;','type zeroGradient;')
fld('k','volScalarField','[0 2 -2 0 0 0 0]',k,f'type fixedValue;value uniform {k};','type zeroGradient;',f'type kqRWallFunction;value uniform {k};')
om=k**.5/(.55*.07*.03); fld('omega','volScalarField','[0 0 -1 0 0 0 0]',om,f'type fixedValue;value uniform {om};','type zeroGradient;',f'type omegaWallFunction;value uniform {om};')
fld('nut','volScalarField','[0 2 -1 0 0 0 0]',0,'type calculated;value uniform 0;','type calculated;value uniform 0;','type nutkWallFunction;value uniform 0;')
