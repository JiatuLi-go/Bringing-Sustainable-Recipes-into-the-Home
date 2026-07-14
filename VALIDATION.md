{
    "sample":  {
                   "n_recipes":  7521,
                   "n_reviews":  219576,
                   "n_cuisine_labels":  18,
                   "macro_region_counts":  {
                                               "Anglo-American":  4011,
                                               "Continental European":  1651,
                                               "Asian":  1027,
                                               "Latin American":  627,
                                               "African/Middle Eastern":  205
                                           },
                   "median_reviews_per_recipe":  16.0,
                   "reviews_per_recipe_q25":  12.0,
                   "reviews_per_recipe_q75":  26.0
               },
    "descriptives":  {
                         "household_acceptance_mean_pct":  8.11286354699448,
                         "household_acceptance_sd_pct":  7.42613001027173,
                         "negative_review_rate_mean_pct":  7.304360270957651,
                         "negative_review_rate_sd_pct":  8.396078707632912,
                         "mean_star_rating":  4.6927026942593795,
                         "mean_star_rating_sd":  0.24742584335337295,
                         "five_star_rate_mean_pct":  78.10426171444902,
                         "five_star_rate_sd_pct":  15.018359066452083,
                         "remake_intention_mean_pct":  11.03280090485111,
                         "remake_intention_sd_pct":  8.419513753093339,
                         "review_dsem_any_count":  5212,
                         "review_dsem_any_prevalence_pct":  2.373665610084891,
                         "review_dsem_hit_rate_pct":  3.263562502277116
                     },
    "baseline_household_acceptance_model":  {
                                                "distance_beta_pp":  -0.6090994194926831,
                                                "distance_se_pp":  0.08720008842746327,
                                                "distance_p":  2.8469775935358362E-12,
                                                "sustainability_beta_pp":  -0.9181903959418555,
                                                "sustainability_se_pp":  0.10106724942148045,
                                                "sustainability_p":  1.0375118461586568E-19,
                                                "distance_x_sustainability_beta_pp":  -0.08867144138952864,
                                                "distance_x_sustainability_se_pp":  0.07917039634684783,
                                                "distance_x_sustainability_p":  0.26271054612981815,
                                                "weights":  "sqrt(n_reviews_total)",
                                                "fixed_effects":  [
                                                                      "cuisine_primary",
                                                                      "category_primary"
                                                                  ],
                                                "covariates":  [
                                                                   "CAS_text",
                                                                   "n_ingredients",
                                                                   "n_steps",
                                                                   "calories",
                                                                   "log_n_reviews"
                                                               ]
                                            },
    "crossfitted_models":  {
                               "household_acceptance":  {
                                                            "b_res":  0.001259551203825061,
                                                            "b_dist":  -0.007287274062868426,
                                                            "b_sus":  -0.009018991986979193,
                                                            "b_cas":  -0.0003591664008046674,
                                                            "b_inter":  0.0031398493246609354,
                                                            "se_inter_clu":  0.0006010908515698981,
                                                            "p_inter_clu":  1.7549158478649566E-07,
                                                            "se_inter_hc1":  0.000576947054125069,
                                                            "p_inter_hc1":  5.2632653900395465E-08,
                                                            "se_res_clu":  0.0009962370372740054,
                                                            "p_res_clu":  0.20611923001741927,
                                                            "b_dist_hc1":  -0.007287274062868426,
                                                            "se_dist_hc1":  0.000850592759128477,
                                                            "p_dist_hc1":  1.0594967401091228E-17,
                                                            "b_sus_hc1":  -0.009018991986979193,
                                                            "se_sus_hc1":  0.0009389771495403617,
                                                            "p_sus_hc1":  7.6066291421148144E-22,
                                                            "n":  15042,
                                                            "n_recipes":  7521,
                                                            "r2":  0.05484727600112482,
                                                            "outcome_mean":  0.08114448603240786
                                                        },
                               "negative_review_rate":  {
                                                            "b_res":  0.002608717230662682,
                                                            "b_dist":  -0.0033953845293121817,
                                                            "b_sus":  -0.0009621308993046267,
                                                            "b_cas":  0.005517447966395778,
                                                            "b_inter":  -0.002424396930250912,
                                                            "se_inter_clu":  0.0007610872889266247,
                                                            "p_inter_clu":  0.0014453470367968482,
                                                            "se_inter_hc1":  0.00070880424345049,
                                                            "p_inter_hc1":  0.0006252818077683594,
                                                            "se_res_clu":  0.0010387330058954035,
                                                            "p_res_clu":  0.012023919581040635,
                                                            "b_dist_hc1":  -0.0033953845293121817,
                                                            "se_dist_hc1":  0.0009163831104549445,
                                                            "p_dist_hc1":  0.0002112223361382841,
                                                            "b_sus_hc1":  -0.0009621308993046267,
                                                            "se_sus_hc1":  0.0010331678065309937,
                                                            "p_sus_hc1":  0.3517275732918388,
                                                            "n":  15042,
                                                            "n_recipes":  7521,
                                                            "r2":  0.036192689334961115,
                                                            "outcome_mean":  0.073077297654229
                                                        },
                               "mean_star_rating":  {
                                                        "b_res":  -0.019422014955630364,
                                                        "b_dist":  -0.0008716639509143906,
                                                        "b_sus":  0.0056351868433851815,
                                                        "b_cas":  -0.0300806008656793,
                                                        "b_inter":  0.009912424435428526,
                                                        "se_inter_clu":  0.003758191315863835,
                                                        "p_inter_clu":  0.008350685984184415,
                                                        "se_inter_hc1":  0.0034756025726810375,
                                                        "p_inter_hc1":  0.004344486868539029,
                                                        "se_res_clu":  0.0052158841047068635,
                                                        "p_res_clu":  0.00019637979790309776,
                                                        "b_dist_hc1":  -0.0008716639509143906,
                                                        "se_dist_hc1":  0.0045114322917685435,
                                                        "p_dist_hc1":  0.8467927510956155,
                                                        "b_sus_hc1":  0.0056351868433851815,
                                                        "se_sus_hc1":  0.005049264574946272,
                                                        "p_sus_hc1":  0.2644045377361941,
                                                        "n":  15042,
                                                        "n_recipes":  7521,
                                                        "r2":  0.026822264591514378,
                                                        "outcome_mean":  4.448709812071519
                                                    },
                               "five_star_rate":  {
                                                      "b_res":  -0.009465091287699857,
                                                      "b_dist":  -0.014180861023590553,
                                                      "b_sus":  0.0023563641191001517,
                                                      "b_cas":  -0.009294185387574391,
                                                      "b_inter":  0.0010296064714367117,
                                                      "se_inter_clu":  0.0011996858407530926,
                                                      "p_inter_clu":  0.3907654310746038,
                                                      "se_inter_hc1":  0.001113717762743391,
                                                      "p_inter_hc1":  0.3552380138578284,
                                                      "se_res_clu":  0.0019312267583327354,
                                                      "p_res_clu":  9.5312626595770586E-07,
                                                      "b_dist_hc1":  -0.014180861023590553,
                                                      "se_dist_hc1":  0.0015732414236510138,
                                                      "p_dist_hc1":  1.9906349817218467E-19,
                                                      "b_sus_hc1":  0.0023563641191001517,
                                                      "se_sus_hc1":  0.0017932372348232434,
                                                      "p_sus_hc1":  0.18883674762955327,
                                                      "n":  15042,
                                                      "n_recipes":  7521,
                                                      "r2":  0.030698780030562034,
                                                      "outcome_mean":  0.7404204090397174
                                                  },
                               "remake_intention":  {
                                                        "b_res":  -0.001700748628394072,
                                                        "b_dist":  0.0078089144837457936,
                                                        "b_sus":  -0.001087487047184864,
                                                        "b_cas":  -0.0005521680910989136,
                                                        "b_inter":  0.0008789490644325332,
                                                        "se_inter_clu":  0.0006078493832867182,
                                                        "p_inter_clu":  0.14817772960186607,
                                                        "se_inter_hc1":  0.000589294895575724,
                                                        "p_inter_hc1":  0.13582326950776788,
                                                        "se_res_clu":  0.0010693225925311237,
                                                        "p_res_clu":  0.11172403181684165,
                                                        "b_dist_hc1":  0.0078089144837457936,
                                                        "se_dist_hc1":  0.0008720488448372084,
                                                        "p_dist_hc1":  3.4073613547381812E-19,
                                                        "b_sus_hc1":  -0.001087487047184864,
                                                        "se_sus_hc1":  0.0010662975954978699,
                                                        "p_sus_hc1":  0.3077891767739055,
                                                        "n":  15042,
                                                        "n_recipes":  7521,
                                                        "r2":  0.038952816407193724,
                                                        "outcome_mean":  0.11029121647073613
                                                    },
                               "offset_pct_vs_crossfit_distance_main":  43.086746807832064,
                               "stability":  {
                                                 "Fam":  {
                                                             "mean_b":  0.003137897778930529,
                                                             "sd_b":  0.000298945488258635,
                                                             "pct_positive":  100.0,
                                                             "p05":  0.00267314717979798,
                                                             "p95":  0.0036380639876223025
                                                         },
                                                 "Neg":  {
                                                             "mean_b":  -0.0020821518347393193,
                                                             "sd_b":  0.0003055600138155382,
                                                             "pct_positive":  0.0,
                                                             "p05":  -0.002524390726649755,
                                                             "p95":  -0.0016478211016793952
                                                         },
                                                 "Rating":  {
                                                                "mean_b":  0.008145542464048717,
                                                                "sd_b":  0.0014869800089743635,
                                                                "pct_positive":  100.0,
                                                                "p05":  0.0058818789998124205,
                                                                "p95":  0.010448510238164337
                                                            },
                                                 "FiveStar":  {
                                                                  "mean_b":  0.00038961673503123094,
                                                                  "sd_b":  0.0005019988375821624,
                                                                  "pct_positive":  79.0,
                                                                  "p05":  -0.00043229063267438396,
                                                                  "p95":  0.001110406193889553
                                                              },
                                                 "Remake":  {
                                                                "mean_b":  0.0015240057103683476,
                                                                "sd_b":  0.00027873630767538335,
                                                                "pct_positive":  100.0,
                                                                "p05":  0.0010998181929952337,
                                                                "p95":  0.0019776002555923723
                                                            }
                                             }
                           },
    "within_recipe_rating_models":  {
                                        "overall":  {
                                                        "b":  0.11522794982429495,
                                                        "se":  0.01107110392709025,
                                                        "p":  2.2798200847971419E-25,
                                                        "n_reviews":  219576,
                                                        "n_recipes":  7521
                                                    },
                                        "low_distance":  {
                                                             "b":  0.12630712771184704,
                                                             "se":  0.01641143411999602,
                                                             "p":  1.4007561692736644E-14,
                                                             "n_reviews":  73577,
                                                             "n_recipes":  2429
                                                         },
                                        "medium_distance":  {
                                                                "b":  0.10639948597043496,
                                                                "se":  0.019898421010533282,
                                                                "p":  8.9358793144648508E-08,
                                                                "n_reviews":  72831,
                                                                "n_recipes":  3008
                                                            },
                                        "high_distance":  {
                                                              "b":  0.09759261091143975,
                                                              "se":  0.02199732664080775,
                                                              "p":  9.1404943453144721E-06,
                                                              "n_reviews":  73168,
                                                              "n_recipes":  2084
                                                          }
                                    }
}
