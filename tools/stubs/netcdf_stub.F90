MODULE netcdf
   !!======================================================================
   !! Type-checking stand-in for the NetCDF-Fortran 90 API, used ONLY by
   !! tools/check.sh (gfortran -fsyntax-only). It is never linked or run.
   !! Every dummy argument is assumed-type/assumed-rank and optional, so any
   !! call that is valid against the real library also passes here; the real
   !! library is only needed for an actual build (makenemo on the HPC).
   !! Keyword names follow the real API (start, count, values, len, ...).
   !!======================================================================
   IMPLICIT NONE
   INTEGER, PARAMETER :: nf90_noerr = 0, nf90_nowrite = 0, nf90_write = 1, nf90_share = 2048
   INTEGER, PARAMETER :: nf90_clobber = 0, nf90_noclobber = 4, nf90_fill = 0, nf90_nofill = 256
   INTEGER, PARAMETER :: nf90_64bit_offset = 512, nf90_classic_model = 256, nf90_netcdf4 = 4096, nf90_hdf5 = 4096
   INTEGER, PARAMETER :: nf90_unlimited = 0, nf90_global = 0, nf90_max_name = 256, nf90_max_var_dims = 1024
   INTEGER, PARAMETER :: nf90_sizehint_default = 0
   INTEGER, PARAMETER :: nf90_byte = 1, nf90_char = 2, nf90_short = 3, nf90_int = 4, nf90_float = 5, nf90_double = 6
   INTEGER, PARAMETER :: nf90_int1 = 1, nf90_int2 = 3, nf90_int4 = 4, nf90_real = 5, nf90_real4 = 5, nf90_real8 = 6
   REAL(4), PARAMETER :: nf90_fill_real = 9.96921e+36, nf90_fill_real4 = 9.96921e+36, nf90_fill_float = 9.96921e+36
   REAL(8), PARAMETER :: nf90_fill_real8 = 9.9692099683868690d+36, nf90_fill_double = 9.9692099683868690d+36
CONTAINS
   INTEGER FUNCTION nf90_open( path, mode, ncid, chunksize, cache_size, cache_nelems, cache_preemption, comm, info )
      TYPE(*), DIMENSION(..), OPTIONAL :: path, mode, ncid, chunksize, cache_size, cache_nelems, cache_preemption, comm, info
      nf90_open = 0
   END FUNCTION
   INTEGER FUNCTION nf90_create( path, cmode, ncid, initialsize, chunksize, cache_size, cache_nelems, cache_preemption, comm, info )
      TYPE(*), DIMENSION(..), OPTIONAL :: path, cmode, ncid, initialsize, chunksize, cache_size, cache_nelems, cache_preemption, comm, info
      nf90_create = 0
   END FUNCTION
   INTEGER FUNCTION nf90_close( ncid )
      TYPE(*), DIMENSION(..) :: ncid
      nf90_close = 0
   END FUNCTION
   INTEGER FUNCTION nf90_sync( ncid )
      TYPE(*), DIMENSION(..) :: ncid
      nf90_sync = 0
   END FUNCTION
   INTEGER FUNCTION nf90_redef( ncid )
      TYPE(*), DIMENSION(..) :: ncid
      nf90_redef = 0
   END FUNCTION
   INTEGER FUNCTION nf90_enddef( ncid, h_minfree, v_align, v_minfree, r_align )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, h_minfree, v_align, v_minfree, r_align
      nf90_enddef = 0
   END FUNCTION
   INTEGER FUNCTION nf90_set_fill( ncid, fillmode, old_mode )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, fillmode, old_mode
      nf90_set_fill = 0
   END FUNCTION
   CHARACTER(len=80) FUNCTION nf90_strerror( ncerr )
      TYPE(*), DIMENSION(..) :: ncerr
      nf90_strerror = ' '
   END FUNCTION
   INTEGER FUNCTION nf90_inquire( ncid, nDimensions, nVariables, nAttributes, unlimitedDimId, formatNum )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, nDimensions, nVariables, nAttributes, unlimitedDimId, formatNum
      nf90_inquire = 0
   END FUNCTION
   INTEGER FUNCTION nf90_inquire_dimension( ncid, dimid, name, len )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, dimid, name, len
      nf90_inquire_dimension = 0
   END FUNCTION
   INTEGER FUNCTION nf90_inquire_variable( ncid, varid, name, xtype, ndims, dimids, nAtts, contiguous, chunksizes, &
      &                                    deflate_level, shuffle, fletcher32, endianness, cache_size, cache_nelems, cache_preemption )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, varid, name, xtype, ndims, dimids, nAtts, contiguous, chunksizes, &
         &                                deflate_level, shuffle, fletcher32, endianness, cache_size, cache_nelems, cache_preemption
      nf90_inquire_variable = 0
   END FUNCTION
   INTEGER FUNCTION nf90_inquire_attribute( ncid, varid, name, xtype, len, attnum )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, varid, name, xtype, len, attnum
      nf90_inquire_attribute = 0
   END FUNCTION
   INTEGER FUNCTION nf90_inq_attname( ncid, varid, attnum, name )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, varid, attnum, name
      nf90_inq_attname = 0
   END FUNCTION
   INTEGER FUNCTION nf90_inq_varid( ncid, name, varid )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, name, varid
      nf90_inq_varid = 0
   END FUNCTION
   INTEGER FUNCTION nf90_inq_dimid( ncid, name, dimid )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, name, dimid
      nf90_inq_dimid = 0
   END FUNCTION
   INTEGER FUNCTION nf90_def_dim( ncid, name, len, dimid )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, name, len, dimid
      nf90_def_dim = 0
   END FUNCTION
   INTEGER FUNCTION nf90_def_var( ncid, name, xtype, dimids, varid, contiguous, chunksizes, deflate_level, shuffle, &
      &                           fletcher32, endianness, cache_size, cache_nelems, cache_preemption )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, name, xtype, dimids, varid, contiguous, chunksizes, deflate_level, shuffle, &
         &                                fletcher32, endianness, cache_size, cache_nelems, cache_preemption
      nf90_def_var = 0
   END FUNCTION
   INTEGER FUNCTION nf90_def_var_chunking( ncid, varid, contiguous, chunksizes )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, varid, contiguous, chunksizes
      nf90_def_var_chunking = 0
   END FUNCTION
   INTEGER FUNCTION nf90_def_var_deflate( ncid, varid, shuffle, deflate, deflate_level )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, varid, shuffle, deflate, deflate_level
      nf90_def_var_deflate = 0
   END FUNCTION
   INTEGER FUNCTION nf90_get_att( ncid, varid, name, values )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, varid, name, values
      nf90_get_att = 0
   END FUNCTION
   INTEGER FUNCTION nf90_put_att( ncid, varid, name, values )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, varid, name, values
      nf90_put_att = 0
   END FUNCTION
   INTEGER FUNCTION nf90_copy_att( ncid_in, varid_in, name, ncid_out, varid_out )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid_in, varid_in, name, ncid_out, varid_out
      nf90_copy_att = 0
   END FUNCTION
   INTEGER FUNCTION nf90_del_att( ncid, varid, name )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, varid, name
      nf90_del_att = 0
   END FUNCTION
   INTEGER FUNCTION nf90_rename_att( ncid, varid, curname, newname )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, varid, curname, newname
      nf90_rename_att = 0
   END FUNCTION
   INTEGER FUNCTION nf90_rename_dim( ncid, dimid, name )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, dimid, name
      nf90_rename_dim = 0
   END FUNCTION
   INTEGER FUNCTION nf90_rename_var( ncid, varid, newname )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, varid, newname
      nf90_rename_var = 0
   END FUNCTION
   INTEGER FUNCTION nf90_get_var( ncid, varid, values, start, count, stride, map )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, varid, values, start, count, stride, map
      nf90_get_var = 0
   END FUNCTION
   INTEGER FUNCTION nf90_put_var( ncid, varid, values, start, count, stride, map )
      TYPE(*), DIMENSION(..), OPTIONAL :: ncid, varid, values, start, count, stride, map
      nf90_put_var = 0
   END FUNCTION
END MODULE netcdf
