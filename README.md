# NEMO 4.2.3: wave interface fixes and forced-mode extensions

[![NEMO 4.2.3](https://img.shields.io/badge/NEMO-4.2.3-1f3a68)](https://forge.nemo-ocean.eu/nemo/nemo/-/tree/4.2.3)
[![Documentation (PDF)](https://img.shields.io/badge/documentation-PDF-2a78d6)](doc/nemo423_wave_patches.pdf)
[![Licence: CeCILL](https://img.shields.io/badge/licence-CeCILL%20v2-555)](LICENSE)

This repository holds the NEMO 4.2.3 ocean model with 23 bug fixes (W01–W23) to the code that handles surface waves,
and 8 extensions (E01–E08) that let wave options, which so far needed a coupled wave model, read their input from files.

> ### 📄 [Read the documentation (PDF, 43 pages)](doc/nemo423_wave_patches.pdf)
> Each change has its own entry:
> - the problem, explained for readers who have not read the code;
> - its basis: a line of NEMO code, or a paper and equation;
> - the fix;
> - a side-by-side box, NEMO 4.2.3 on the left and the patched code on the right, generated from the diff.
>
> The appendices list what I deferred, further limitations of the wave code, and bugs found in NEMO 5.0.2.
>
> [![Example entry from the documentation: W02](doc/figures/readme_preview.png)](doc/nemo423_wave_patches.pdf)

## Background
Surface waves change how the ocean takes up momentum and energy from the wind. NEMO can take wave information in two
ways:
- from a wave model running alongside it, exchanged through the OASIS coupler (*coupled mode*);
- from files written beforehand, for example a wave reanalysis (*forced mode*).

In the released NEMO 4.2.3, several wave options work only in coupled mode, and some of the wave code has bugs.
I needed forced-mode runs, so I reviewed this code, fixed what I found and made the coupled-only options readable from files.

Terms used below and in the documentation:
- **Stokes drift**: the net drift of water under passing waves, in the direction of the waves, strongest at the surface.
  NEMO adds it to the advection of momentum and tracers and to the Coriolis force (*Stokes–Coriolis force*).
- **Wave-modified wind stress**: part of the wind's momentum first goes into growing waves. The stress that
  reaches the ocean (τ<sub>oc</sub>) differs from the air-side stress (τ<sub>a</sub>). NEMO scales its stress by the
  ratio τ<sub>oc</sub>/τ<sub>a</sub> (`ln_tauoc`), or corrects it with the stress vectors into and out of the waves (`ln_taw`).
- **Charnock parameter**: sets the roughness of the sea surface felt by the wind, and so the drag. It depends on the
  sea state, and a wave model can supply it.
- **Wave-breaking energy flux Φ<sub>oc</sub>**: turbulent energy injected by breaking waves into the upper ocean, used as
  the surface condition of the turbulence (TKE) scheme.
- **Langmuir cells**: vortices driven by wind and Stokes drift together, which deepen mixing.
- **Bernoulli head J**: a pressure term that waves add to the wave-averaged momentum equations.
- **Bulk formulae**: compute the air–sea fluxes from wind, air temperature and humidity. NEMO offers several
  algorithms (NCAR, ECMWF, COARE 3.6), which differ in how they use wave information.
- **Namelist**: NEMO's run-time settings file. Switches are named `ln_…`, input files `sn_…`.
- **makenemo / MY_SRC**: NEMO's build script, and a configuration's folder of modified source files. makenemo compiles
  a file from MY_SRC in place of the file of the same name in `src/`.

## Status
- Every changed file passes `gfortran -fsyntax-only` together with all 278 files of `src/OCE` it depends on
  (see [Checking without a build](#checking-without-a-build)).
- The changes have **not yet been built with makenemo or tested in model runs**. I will update this section after
  the first test runs.

## What changed
Each item is one commit whose message starts with its ID; find it with `git log --grep '^W02:'`.

**Part I: bug fixes** (files under `src/OCE/`)

| ID | Change | Files |
|---|---|---|
| W01 | The wave stress modification is applied once per stress update; before, it compounded at every time step | SBC/sbcmod |
| W02 | The stress ratio τ<sub>oc</sub>/τ<sub>a</sub> is averaged onto velocity points from the correct neighbour; before, coastal points got half the stress | SBC/sbcmod |
| W03 | Safeguard: invalid stress ratios at sea points (0, fill values, NaN) are replaced by 1 and counted | SBC/sbcmod |
| W04 | The ECMWF bulk algorithm no longer overwrites the wave Charnock parameter | SBC/sbcblk_algo_ecmwf |
| W05 | The wave-breaking surface condition of the TKE scheme no longer divides by zero on land | ZDF/zdftke |
| W06 | The wave fields are read with every type of surface forcing, not only bulk or ABL | SBC/sbcmod |
| W07 | Namelist comments on Stokes advection corrected; warning when Stokes drift runs without the Stokes–Coriolis force | SBC/sbcwave, namelist_ref |
| W08 | Removed a start-up branch that never runs, and its division by zero | SBC/sbcwave |
| W09 | Warning that the vortex force is not correct; the fix is deferred (documentation, Appendix A) | DYN/dynvor |
| W10 | The Stokes–Coriolis force is no longer dropped when momentum trends are diagnosed | DYN/dynvor |
| W11 | The explicit free surface includes the Stokes transport in the sea surface height | DYN/sshwzv |
| W12 | NCAR bulk with the wave drag coefficient: the height correction of the drag is added | SBC/sbcblk_algo_ncar |
| W13 | ECMWF bulk: no 1 mm cap on the roughness length when the wave Charnock parameter is used | SBC/sbcblk_algo_ecmwf |
| W14 | Coupled Stokes transport is received before the Stokes drift profile uses it | SBC/sbccpl |
| W15 | Partly coupled Stokes drift: no write outside the array of input fields | SBC/sbcwave |
| W16 | Coupled Stokes drift: the other wave fields are read from file | SBC/sbcwave |
| W17 | The Bernoulli head acts with the correct sign (−∇J) | DYN/dynspg |
| W18 | Warning that the GLS turbulence scheme ignores the wave-breaking energy flux | ZDF/zdfgls |
| W19 | Wave test case: stop for options it cannot feed, warn for those it switches off | SBC/sbcwave, ZDF/zdfswm |
| W20 | The wave-breaking TKE flux condition no longer gives NaN on land, which could spread to coastal sea points | ZDF/zdftke |
| W21 | With the Stokes drift shear, negative shear production no longer gives the strong mixing of neutral water in stable water | ZDF/zdftke |
| W22 | Surface currents sent to a coupled wave model are at T points: treated as such, warning if the namelist says U,V | SBC/sbccpl, namelist_ref |
| W23 | Coupled Stokes drift and wave stress vectors change sign across the north fold (global grids) | SBC/sbccpl |

**Part II: forced-mode extensions** (new namelist entries are in `cfgs/SHARED/namelist_ref`)

| ID | Change | Files |
|---|---|---|
| E01 | Wave-breaking energy flux Φ<sub>oc</sub> read from file (`sn_phioc`) | SBC/sbcwave, ZDF/zdftke |
| E02 | Langmuir cells use the Stokes drift read from file | ZDF/zdftke |
| E03 | Stokes drift shear in the turbulence production, also with the Stokes drift read from file | ZDF/zdfsh2, SBC/sbcwave |
| E04 | Wave drag coefficient with the bulk formulae: the run stops only for algorithms that ignore it | SBC/sbcblk, sbcmod, sbcwave |
| E05 | Wave Charnock parameter read from file (`sn_charn`) | SBC/sbcwave, sbcblk, sbcmod |
| E06 | COARE 3.6 bulk uses the wave Charnock parameter | SBC/sbcblk_algo_coare3p6, sbcblk, sbcmod |
| E07 | Wave stress vectors (`ln_taw`) read from file; averaged onto velocity points unless the coupler delivers them there; added to or replacing the stress (`nn_taw`) | SBC/sbcwave, sbcmod, sbccpl |
| E08 | Bernoulli head read from file (`sn_bhd`) | SBC/sbcwave |

**Part III: other fixes** (bugs outside the wave interface)

| ID | Change | Files |
|---|---|---|
| O01 | Solar penetration (`ln_traqsr`): the level below which the light is ignored is deep enough in every sea column and the same on all MPI processes; before, results depended on the domain decomposition, and with terrain-following levels the light could be cut off on the shelf ([NEMO forum topic 756](https://nemo-ocean.discourse.group/t/756), [forge issue #372](https://forge.nemo-ocean.eu/nemo/nemo/-/issues/372)) | trc_oce |
| O02 | Open boundaries with momentum trend diagnostics (`ln_dyn_trd` and others): the boundary trend arrays were allocated twice, so the run stopped at the first time step | BDY/bdydyn |

## Using it
- **Build this tree** with makenemo, as any NEMO 4.2.3 configuration.
- **Add the changes to an existing configuration**:
  - copy the changed files (`git diff --name-only v4.2.3-pristine -- src`) into its MY_SRC folder;
  - add the new namelist entries (`git diff v4.2.3-pristine -- cfgs/SHARED/namelist_ref`) to its `namelist_ref`;
  - if the configuration already has its own version of a changed file, merge the change into it, e.g. with `git merge-file`.
- **Take single items** as patches: `tools/upstream_patch.sh` writes one patch per commit against NEMO 4.2.3.

## For NEMO developers
- The first commit is NEMO 4.2.3 as released: tag `4.2.3`, commit `2bc5a95a` of https://forge.nemo-ocean.eu/nemo/nemo.git,
  tagged `v4.2.3-pristine` here.
- Every later code commit is one self-contained item, and every modified Fortran line carries a comment `! M.C. W02`
  (with its item ID).
- Related forge issues and forum threads are linked in each item:
  - forge issues [#58](https://forge.nemo-ocean.eu/nemo/nemo/-/issues/58), [#244](https://forge.nemo-ocean.eu/nemo/nemo/-/issues/244),
    [#657](https://forge.nemo-ocean.eu/nemo/nemo/-/issues/657) and [#790](https://forge.nemo-ocean.eu/nemo/nemo/-/issues/790);
  - [NEMO forum topic 788](https://nemo-ocean.discourse.group/t/788).
- Bugs that exist only in NEMO 5.0.2 are listed in Appendix C of the documentation, one of them reported as
  [forge issue #824](https://forge.nemo-ocean.eu/nemo/nemo/-/issues/824).

You are welcome to take any of these changes into NEMO, in whole or in part. I am glad to help, or to adapt an item to
the current branch.

## Checking without a build
`tools/check.sh` runs `gfortran -fsyntax-only` on all of `src/OCE` in module-dependency order. It reports wrong names,
types, ranks or argument counts, and links nothing: NetCDF and MPI are replaced by permissive stand-ins (`tools/stubs/`),
and XIOS and OASIS are off. With `--overlay DIR` it also checks the tree as makenemo would build it with the MY_SRC
folder `DIR`.
```
tools/check.sh                                     # files changed against HEAD
tools/check.sh --overlay /path/to/cfg/MY_SRC src/OCE/SBC/sbcwave.F90
```

## How this was made
This work is part of a larger project in which I try to understand NEMO's wave forcing and coupling options, for a
regional configuration of the Black Sea. I did it together with Claude Code, Anthropic's coding agent:
1. **Review.** Claude read the wave-related code of NEMO 4.2.0, 4.2.3 and 5.0.2 together with the papers and manuals
   the implementation rests on: Breivik et al. (2015, 2016), Couvelard et al. (2020), Wu et al. (2019), the NEMO manual,
   the ECMWF IFS documentation, Large and Yeager (2004), Edson et al. (2013) and the WAVEWATCH III source; full references
   are in the documentation. From this it kept a register of suspected bugs, each marked as shown by the code alone or as
   needing a model run, and checked numerical claims with small Python replicas of the Fortran.
2. **One change at a time.** For each item:
   - Claude presented the problem and its basis;
   - it drafted the code change and the documentation entry, with the code box generated from the diff;
   - it ran the syntax check;
   - I reviewed the change side by side (meld) and in the PDF, and approved, modified, deferred or rejected it;
   - only an approved item was committed, as one commit.
3. **Rules.** Claude followed written rules for the documentation:
   - cite line numbers of unpatched NEMO 4.2.3;
   - for a "code logic" argument, cite the line that defines the convention (for example the grid staggering);
   - give every paper a reference;
   - explain each namelist option and variable in plain words where it first appears.

I reviewed and approved every change, and any remaining errors are mine. Reports and corrections are welcome as
GitHub issues.

## Layout
```
src/  ext/IOIPSL/  cfgs/SHARED/namelist_ref   NEMO 4.2.3, patched in place
doc/        nemo423_wave_patches.pdf; its LaTeX source, items/<ID>.tex (text), generated/<ID>.tex (code boxes)
tools/      check.sh + fsyntax.py + stubs/ (syntax check), diff2tex.py (code boxes), upstream_patch.sh
```

## Author and licence
Mathurin Choblet (University of Liège and Helmholtz-Zentrum Hereon).
NEMO is distributed under the CeCILL licence ([LICENSE](LICENSE)); the changes here are under the same licence.
