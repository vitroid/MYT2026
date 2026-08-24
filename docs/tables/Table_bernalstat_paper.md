**Table.** `bernalstat` validation (`paper`). Fragment orientation vs BernalAtlas. pass if D_KL ≤ 0.05 bit. hexagon / small_barrelan share crystal H; R5k shows hexagon near ideal while wurtzitane is not.

| id | phase | role | fragment | n_mol | dKL_bits | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| H | Ih | disordered | wurtzitane | 65,536 | 0.01917 | pass |
| C | Ic | disordered | adamantane | 32,768 | 0.003513 | pass |
| H | Ih | disordered (=H) | hexagon | 65,536 | 0.0003811 | pass |
| H | Ih | disordered (=H) | small_barrelan | 65,536 | 0.002272 | pass |
| F | XI_f | ordered | wurtzitane | 65,536 | 9.446 | fail |
| R0 | XI_a | Rahman 0 (=A) | wurtzitane | 65,536 | 8.446 | fail |
| R0 | XI_a | Rahman 0 (=A) | hexagon | 65,536 | 0.823 | fail |
| R5k | XI_a | Rahman 5k | wurtzitane | 65,536 | 0.943 | fail |
| R5k | XI_a | Rahman 5k | hexagon | 65,536 | 0.0461 | pass |
| R10k | XI_a | Rahman 10k | wurtzitane | 65,536 | 0.1299 | borderline |
| R10k | XI_a | Rahman 10k | hexagon | 65,536 | 0.006042 | pass |
| R15k | XI_a | Rahman 15k | wurtzitane | 65,536 | 0.03546 | pass |
| R15k | XI_a | Rahman 15k | hexagon | 65,536 | 0.001009 | pass |
| R20k | XI_a | Rahman 20k | wurtzitane | 65,536 | 0.02382 | pass |
| R20k | XI_a | Rahman 20k | hexagon | 65,536 | 0.0006533 | pass |
| R159k | XI_a | Rahman 159k | wurtzitane | 65,536 | 0.01827 | pass |
| R159k | XI_a | Rahman 159k | hexagon | 65,536 | 0.0003293 | pass |
| P16 | Ih | polar 16 | wurtzitane | 65,536 | 0.01891 | pass |
| P32 | Ih | polar 32 | wurtzitane | 65,536 | 0.01841 | pass |
| P48 | Ih | polar 48 | wurtzitane | 65,536 | 0.01912 | pass |
| P64 | Ih | polar 64 | wurtzitane | 65,536 | 0.01936 | pass |
| P80 | Ih | polar 80 | wurtzitane | 65,536 | 0.02031 | pass |
