MODULE mpi
   !! Type-checking stand-in for the MPI Fortran module, used ONLY by tools/check.sh (never linked or run).
   IMPLICIT NONE
   INCLUDE 'mpif.h'
END MODULE mpi
