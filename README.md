# OpenNeuro Average (onavg) cortical surface template

A template of the human cerebral cortex whose vertices sample the cortex uniformly, built from the
anatomical surfaces of 1,031 participants of 30 OpenNeuro datasets by Feilong et al. (2024).
The usual surface templates, fsaverage (Fischl et al., 1999) and fs_LR (Van Essen et al., 2012),
place their vertices on a subdivided icosahedron on the sphere, so the distance between vertices on
the cortex varies from region to region; onavg chooses its vertices on the cortex itself.
The authors describe the template and how to use it at https://feilong.github.io/tpl-onavg/.

## Participants

1,031 participants of 30 OpenNeuro datasets (Markiewicz et al., 2021) released under CC0 or the
PDDL: ds000031, ds000201, ds000221, ds000224, ds000256, ds001233, ds001399, ds001499, ds001597,
ds002278, ds002320, ds002330, ds002345, ds002382, ds002634, ds002685, ds002702, ds002737, ds002766,
ds002799, ds003242, ds003452, ds003465, ds003499, ds003653, ds003701, ds003745, ds003752, ds003787
and ds003849.

Each participant had a T1-weighted and a T2-weighted scan that covered the whole cerebral cortex at
1 mm or finer, no visible lesion or abnormality, and a surface reconstruction without errors or
major artifacts. 1,154 participants met these criteria; the same people appeared in more than one
dataset, so their surfaces were averaged into one per person, leaving 1,031. 471 were female,
408 male, 2 nonbinary and 150 unknown. Their mean age was 28.4 years (SD 14.6, range 8 to 81) for
the 767 participants whose age is known. The scans were acquired at 3 T.

## Methods

The structural scans were preprocessed with fMRIPrep 21.0.1 (Esteban et al., 2019; `--anat-only`,
output space fsaverage), which reconstructed the cortical surfaces with FreeSurfer 6.0.1
(Fischl, 2012) and registered them to fsaverage (`sphere.reg`). onavg keeps that registration:
it is a new set of vertices on FreeSurfer's registered sphere, where data are resampled, not a new
registration target.

The vertices minimize a loss that penalizes pairs of vertices that are close to each other: the
sum of 1/d⁴ over the pairs closer than 256 mm divided by the icosahedron order, where d is the
geodesic distance between the two vertices on the anatomical surfaces of the 1,031 participants.
A coarse step chose the vertices among those of an upsampled fsaverage sphere (the best of
200 random starts, for each hemisphere and resolution); a fine step then moved each vertex along
the gradient of the loss. The triangles come from the convex hull of the vertices on the sphere,
with edges flipped according to their length on the anatomical surfaces.

Compared with fsaverage and fs_LR at the same number of vertices, onavg reduced the variation of
the distance between vertices, of the area of vertices and of the number of vertices in a
searchlight across the cortex by 94% on average. On fMRI data of other participants, it improved
the accuracy of classifiers and the agreement of representational geometry between participants,
reaching the same performance with about three quarters of the participants, and it reduced the
computation time of searchlight analyses by 11.5% on average. The paper evaluates the 10k and 41k
densities (Feilong et al., 2024).

## Files

The 10k, 41k, 164k and 655k spheres are those of the authors' repository
(https://github.com/feilong/tpl-onavg). The first author added the `space-fsLR` spheres and the
cortex masks to this template in 2025.

| Files | Content |
|---|---|
| `hemi-{L,R}_den-{10k,41k,164k}_sphere.surf.gii` | The onavg vertices on FreeSurfer's registered sphere (radius 100 mm): 10,242, 40,962 and 163,842 vertices per hemisphere (icosahedron orders 32, 64 and 128, the vertex counts of fsaverage5, fsaverage6 and fsaverage) |
| `hemi-{L,R}_den-655k_sphere.surf.gii` | 655,362 vertices per hemisphere: the 163,842 vertices of the 164k sphere, then one vertex near the middle of each of its edges (`onavg-ico128x2` in neuroboros); the paper does not describe it |
| `hemi-{L,R}_space-fsLR_den-{10k,41k}_sphere.surf.gii` | The 10k and 41k spheres carried to the fs_LR sphere with Connectome Workbench 1.5.0 (Marcus et al., 2011; `wb_command -surface-sphere-project-unproject`, with the fsaverage and fs_LR spheres of the HCP Pipelines), to resample data registered to fs_LR, as sMRIPrep and fMRIPrep do, to onavg |
| `hemi-{L,R}_den-{10k,41k,164k}_desc-cortex_mask.label.gii` | Cortex masks (1 for the cortex, 0 for the medial wall): the standard cortical masks of the authors' neuroboros package, written by `scripts/generate_cortical_masks.py` and stored as int32 labels, as the GIFTI format sets (`scripts/set_label_int32.py`; uint8 until December 2026). At 10k, they keep 9,675 (left) and 9,666 (right) vertices |

The authors also distribute other resolutions, FreeSurfer subject folders and transforms between
templates (https://feilong.github.io/tpl-onavg/), and group maps of the 1,031 participants (sulcal
depth, curvature, vertex area) in the GIN repository of neuroboros
(https://gin.g-node.org/neuroboros/core).

## License

CC0 1.0 (`CC0-1.0`, in `LICENSE`): "Files of the onavg template are released under the CC0
license" (Feilong et al., 2024).

## References

- Esteban O, Markiewicz CJ, Blair RW, Moodie CA, Isik AI, Erramuzpe A, Kent JD, Goncalves M,
  DuPre E, Snyder M, Oya H, Ghosh SS, Wright J, Durnez J, Poldrack RA, Gorgolewski KJ (2019).
  fMRIPrep: a robust preprocessing pipeline for functional MRI. Nat Methods 16(1):111-116.
  https://doi.org/10.1038/s41592-018-0235-4
- Feilong M, Jiahui G, Gobbini MI, Haxby JV (2024). A cortical surface template for human
  neuroscience. Nat Methods 21(9):1736-1742. https://doi.org/10.1038/s41592-024-02346-y
- Fischl B, Sereno MI, Tootell RBH, Dale AM (1999). High-resolution intersubject averaging and a
  coordinate system for the cortical surface. Hum Brain Mapp 8(4):272-284.
  https://doi.org/10.1002/(SICI)1097-0193(1999)8:4%3C272::AID-HBM10%3E3.0.CO;2-4
- Fischl B (2012). FreeSurfer. NeuroImage 62(2):774-781.
  https://doi.org/10.1016/j.neuroimage.2012.01.021
- Marcus DS, Harwell J, Olsen T, Hodge M, Glasser MF, Prior F, Jenkinson M, Laumann T, Curtiss SW,
  Van Essen DC (2011). Informatics and data mining tools and strategies for the Human Connectome
  Project. Front Neuroinform 5:4. https://doi.org/10.3389/fninf.2011.00004
- Markiewicz CJ, Gorgolewski KJ, Feingold F, Blair R, Halchenko YO, Miller E, Hardcastle N,
  Wexler J, Esteban O, Goncalves M, Jwa A, Poldrack R (2021). The OpenNeuro resource for sharing
  of neuroscience data. eLife 10:e71774. https://doi.org/10.7554/eLife.71774
- Van Essen DC, Glasser MF, Dierker DL, Harwell J, Coalson T (2012). Parcellations and hemispheric
  asymmetries of human cerebral cortex analyzed on surface-based atlases. Cereb Cortex
  22(10):2241-2262. https://doi.org/10.1093/cercor/bhr291
