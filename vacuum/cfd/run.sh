cd $1; export OMP_NUM_THREADS=1 OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1
decomposePar -force > log.dec 2>&1; mpirun --oversubscribe -np 2 simpleFoam -parallel > log.run 2>&1; reconstructPar -latestTime > log.rec 2>&1; echo done
