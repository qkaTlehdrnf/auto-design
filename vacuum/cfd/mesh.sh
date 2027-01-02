cd $1; export OMP_NUM_THREADS=1 OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1
rm -rf processor* constant/polyMesh; mv 0 0.orig; M="mpirun --oversubscribe -np 4"
blockMesh > log.bm 2>&1 && decomposePar > log.dec 2>&1 && $M snappyHexMesh -overwrite -parallel > log.snappy 2>&1 && $M topoSet -parallel > log.topo 2>&1 && $M checkMesh -parallel > log.cm 2>&1
grep -E "cells:|Max skew|non-orthogonality Max|Mesh OK" log.cm; rm -rf 0; mv 0.orig 0; for p in processor*; do rm -rf $p/0; cp -r 0 $p/0; done
$M simpleFoam -parallel > log.run 2>&1; echo done $1
