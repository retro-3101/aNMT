## Problematic files:

The following files have non-standard chunk boundaries;
- `MRI-Post/aNMT352_R01_049_post/CKC_BL_2.mat` has only 3 reps. 
  
  ![ERROR: MRI-Post aNMT352_R01_049_post CKC_BL_2.mat True chunk-error incorrect_no_chunks](./images/aNMT352_R01_049_post_CKC_BL_2_True.png) ![ERROR: MRI-Post aNMT352_R01_049_post CKC_BL_2.mat True chunk-error incorrect_no_chunks](./images/aNMT352_R01_049_postCKC_BL_2_False.png)

- `MRI-Post/aNMT396_R01_035_post/CKC_BL_1.mat` has unclear chunk boundaries 

![ERROR: MRI-Post aNMT396_R01_035_post CKC_BL_1.mat False chunk-error incorrect_no_chunks](./images/aNMT396_R01_035_post_CKC_BL_1_False.png) ![ERROR: MRI-Post aNMT396_R01_035_post CKC_BL_1.mat True chunk-error incorrect_no_chunks](./images/aNMT396_R01_035_post_CKC_BL_1_True.png)

- `MRI-Pre/aNMT316_R01_040_pre/CKC_BL_2.mat` has only 1 set 

![ERROR: MRI-Pre aNMT316_R01_040_pre CKC_BL_2.mat False chunk-error incorrect_no_chunks](./images/aNMT316_R01_040_pre_CKC_BL_2_False.png) ![ERROR: MRI-Pre aNMT316_R01_040_pre CKC_BL_2.mat False chunk-error incorrect_no_chunks](./images/aNMT316_R01_040_pre_CKC_BL_2_True.png)

- `MRI-Pre/aNMT322_R01_017_pre/CKC_BL_2.mat`(left) has unclear chunk boundaries 

![ERROR: MRI-Pre aNMT322_R01_017_pre CKC_BL_2.mat True chunk-error incorrect_no_chunks](./images/aNMT322_R01_017_pre_CKC_BL_2_True.png)

- `MRI-Pre/aNMT338_R01_001_pre/CKC_BL_2.mat` does not have data for the right leg
  
- `MRI-Pre/aNMT378_R01_030_pre/CKC_BL_1.mat` has unclear chunk boundaries for the left leg 

![ERROR: MRI-Pre aNMT378_R01_030_pre CKC_BL_1.mat True chunk-error incorrect_no_chunks](./images/aNMT378_R01_030_pre_CKC_BL_1_True.png)

- `MRI-Pre/aNMT380_R01_044_pre` does not have data for any of the files

The following were found since the number of cycles between the left and right leg were not the same.
- `disc/Disc_095/CKC_BL_2.mat` has different number of cycles in the last set. The wrong cycle can be removed

![Disc_095_CKC_BL_2_False_3](images/Disc_095_CKC_BL_2_False_3.png)![Disc_095_CKC_BL_2_True_3](images/Disc_095_CKC_BL_2_True_3.png)

- `MRI-Post\aNMT311_R01_011_post\CKC_BL_1.mat` has different number of cycles. 

![alt text](images/aNMT311_R01_011_post_CKC_BL_1_BOTH_0.png)

- `MRI-Post\aNMT378_R01_030_post\CKC_BL_1.mat` has a different number of cycles in each leg in the final set

![aNMT378_R01_030_post_CKC_BL_1_False_3](images/aNMT378_R01_030_post_CKC_BL_1_Both_3.png)
- `MRI-Post\aNMT380_R01_044_post\CKC_BL_2.mat` has a different number of cycles in each leg in the final set

![aNMT380_R01_044_post_CKC_BL_2_True_3](images/aNMT380_R01_044_post_CKC_BL_2_Both_3.png)
- `MRI-Post\aNMT445_R01_091_post\CKC_BL_1.mat` has a different number of cycles in each leg in the final set 

![aNMT445_R01_091_post_CKC_BL_1_False_3](images/aNMT445_R01_091_post_CKC_BL_1_Both_3.png)
- `MRI-Pre\aNMT343_R01_029_pre` has many problems 

![aNMT343_R01_029_pre_CKC_BL_1_True_0](images/aNMT343_R01_029_pre_CKC_BL_1_Both_0.png)
- `MRI-Pre\aNMT406_R01_037_pre\CKC_BL_2.mat` has extra cycle in the second set 

![aNMT406_R01_037_pre_CKC_BL_2_True_1](images/aNMT406_R01_037_pre_CKC_BL_2_Both_1.png)
