import React from 'react';
const sections: [string,string,[string,string[]][]][] = [
  [
    "01",
    "Overview",
    [
      [
        "Purpose",
        [
          "AnemoScan — Advanced Anemia Screening & Assessment combines hematological measurements, clinical decision rules, supervised machine learning and descriptive population statistics.",
          "Its aim is to organize laboratory findings, characterize anemia severity and morphology and support beta-thalassemia trait screening.",
          "For research and synthetic-data demonstrations; screening findings require professional interpretation."
        ]
      ]
    ]
  ],
  [
    "02",
    "Application features",
    [
      [
        "Screening and history",
        [
          "New screening integrates CBC and available clinical and biochemical information.",
          "History stores consented reports and permits retrieval and deletion."
        ]
      ],
      [
        "Analysis tools",
        [
          "AnemoTrack compares distinct collection dates.",
          "AnemoCompare compares the latest eligible report with matched population statistics."
        ]
      ],
      [
        "Account and reports",
        [
          "Patient profiles, authentication and downloadable screening reports support the workspace.",
          "AnemoTrack requires two distinct collection dates."
        ]
      ]
    ]
  ],
  [
    "03",
    "Clinical methodology",
    [
      [
        "Hemoglobin and morphology",
        [
          "WHO 2024 hemoglobin guidance informs severity classification using applicable age, sex and pregnancy categories.",
          "Adult morphology is characterized by MCV: below 80 fL microcytic, 80–100 fL normocytic, above 100 fL macrocytic."
        ]
      ],
      [
        "Clinical context",
        [
          "Symptoms and history provide supporting context."
        ]
      ]
    ]
  ],
  [
    "04",
    "Dataset inventory",
    [
      [
        "Research inventory",
        [
          "The historical research inventory lists 17 datasets.",
          "Publication and repository titles are linked below. Reference articles and candidate matches are labeled separately from identified dataset sources."
        ]
      ],
      [
        "Actual dataset utilization",
        [
          "Only the HPLC cohort trained the deployed model; NHANES supports population comparisons.",
          "Other entries represent feasibility datasets or literature references, not pooled training data."
        ]
      ]
    ]
  ],
  [
    "05",
    "Primary datasets and preparation",
    [
      [
        "HPLC dataset",
        [
          "HPLC separates hemoglobin fractions and supplies reference labels for beta-thalassemia trait versus HPLC-normal records.",
          "The recorded development cohort contains 12,335 records."
        ]
      ],
      [
        "NHANES datasets",
        [
          "NHANES is a US CDC/NCHS survey combining interviews, examinations and laboratory data.",
          "The integrated 2013–2014 and 2017–2018 tables contain 10,175 × 233 and 9,254 × 266 rows × columns respectively."
        ]
      ],
      [
        "Data preparation",
        [
          "Preparation includes participant linkage by SEQN, unit and variable harmonization, missingness assessment, eligibility selection and target preparation.",
          "Exact exclusion and transformation rules require original experiment documentation."
        ]
      ]
    ]
  ],
  [
    "06",
    "Machine learning methodology",
    [
      [
        "Learning approach and candidate algorithms",
        [
          "Supervised binary classification learns relationships between labeled outcomes and predictors.",
          "Candidate methods discussed during development include logistic regression, decision trees, random forest, Extra Trees, histogram gradient boosting, SVM, KNN, Gaussian naive Bayes, XGBoost, LightGBM, CatBoost and explainable boosting."
        ]
      ],
      [
        "Selected algorithm and integration",
        [
          "CatBoost combines sequential decision trees to capture nonlinear relationships and interactions in tabular data.",
          "The application uses a serialized trained model, not a generative AI API."
        ]
      ]
    ]
  ],
  [
    "07",
    "Deployed beta-thalassemia trait model",
    [
      [
        "Predictors and data partitions",
        [
          "CatBoost uses eight predictors: Hb, RBC, MCV, MCH, MCHC, RDW-CV, age and sex.",
          "Recorded partitions are 7,894 training, 1,974 calibration and 2,467 held-out records.",
          "Internal evaluation only; external clinical validation and training pregnancy eligibility remain unverified. The model distinguishes beta-thalassemia trait from HPLC-normal records, not a specific anemia cause."
        ]
      ],
      [
        "Calibration and threshold",
        [
          "Platt scaling maps model scores to probabilities using a fitted logistic function.",
          "The recorded threshold is 0.0197235603, selected with a sensitivity target of 95%."
        ]
      ]
    ]
  ],
  [
    "08",
    "AnemoTrack methodology",
    [
      [
        "Calculation methods",
        [
          "Absolute change = latest − previous.",
          "Percentage change = 100 × (latest − previous) / previous, when the previous value is nonzero."
        ]
      ],
      [
        "Interpretation",
        [
          "Trends use collection dates and parameter-specific measurements.",
          "Observations use general ranges and measured Hb; numerical improvement alone does not establish treatment response."
        ]
      ]
    ]
  ],
  [
    "09",
    "AnemoCompare methodology",
    [
      [
        "Population and eligibility",
        [
          "US NHANES 2013–2014 and 2017–2018 provide descriptive reference distributions.",
          "Eligible males aged 20–65 and confirmed nonpregnant females aged 20–44 are matched by age and sex.",
          "The survey represents the United States population; comparisons are descriptive, without confidence intervals."
        ]
      ],
      [
        "Statistical calculations",
        [
          "Weighted mean = Σ(w × x) / Σw.",
          "Weighted median is the midpoint of cumulative weight.",
          "Percentile rank is the weighted proportion of values at or below the individual result."
        ]
      ]
    ]
  ],
  [
    "10",
    "Technology and architecture",
    [
      [
        "Frontend and backend",
        [
          "React, TypeScript, CSS and Vite provide the interface.",
          "Python, FastAPI, Pydantic and Uvicorn support backend validation and assessment."
        ]
      ],
      [
        "Scientific computation and reports",
        [
          "CatBoost, scikit-learn, pandas, NumPy and Joblib support model development and inference; ReportLab supports screening PDF generation."
        ]
      ],
      [
        "Accounts and deployment",
        [
          "Supabase Auth and PostgreSQL support accounts and saved reports."
        ]
      ]
    ]
  ],
  [
    "11",
    "Privacy and data handling",
    [
      [
        "Privacy and data handling",
        [
          "Consent-based storage and row-level security policies are designed to restrict access to account-specific records.",
          "Reports are user-submitted, not verified medical records."
        ]
      ]
    ]
  ]
];
const cbc = [["Hb", "Hemoglobin", "g/dL", "Oxygen-carrying protein"], ["RBC", "Red blood cell count", "million/µL", "Erythrocyte concentration"], ["MCV", "Mean corpuscular volume", "fL", "Average cell size"], ["MCH", "Mean corpuscular hemoglobin", "pg", "Hemoglobin per cell"], ["MCHC", "Mean corpuscular hemoglobin concentration", "g/dL", "Intracellular hemoglobin concentration"], ["RDW-CV", "Red cell distribution width", "%", "Variation in cell size"]];
const datasets = ["Turkish anemia", "HPLC thalassemia", "IDA–BTT", "Iraqi thalassemia", "Bangladesh thalassemia", "NHANES 2013–2014", "NHANES 2017–2018", "Hepcidin", "New Delhi pediatric", "Qinghai childhood anemia", "Pregnancy anemia", "Lebanese vitamin B12", "Nepal adolescent anemia", "Indian CBC", "Raw hematological", "AnaDetect", "MSV anemia"];
const datasetSources: Record<number,[string,string][]> = {"0": [["Hybrid models based on genetic algorithm and deep learning algorithms for nutritional Anemia disease classification", "https://doi.org/10.1016/j.bspc.2020.102231"], ["Dataset", "https://doi.org/10.17632/dt89jydgnv.1"]], "1": [["HPLC-based thalassemia screening data", "https://www.kaggle.com/datasets/abhraghoshcmc/hplc-based-thalassemia-screening-data"]], "2": [["A comprehensive case study of deep learning on the detection of alpha thalassemia and beta thalassemia using public and private datasets (related publication; exact file provenance unconfirmed)", "https://doi.org/10.1038/s41598-025-97353-0"]], "3": [["Thalassemia Dataset", "https://doi.org/10.17632/p8rv84hrbs.1"]], "4": [["Thalassemia dataset covering clinical, socioeconomic, and mental health aspects", "https://doi.org/10.1016/j.dib.2025.112082"], ["Matching filename repository", "https://doi.org/10.17632/8kcdkxmcjw.1"], ["Related 24-variable version", "https://doi.org/10.17632/5hjc4vsbmj.1"]], "5": [["NHANES 2013–2014: Data, Documentation, Codebooks", "https://wwwn.cdc.gov/nchs/nhanes/ContinuousNhanes/Default.aspx?BeginYear=2013"]], "6": [["NHANES 2017–2018: Data, Documentation, Codebooks", "https://wwwn.cdc.gov/nchs/nhanes/ContinuousNhanes/Default.aspx?BeginYear=2017"]], "7": [["Hepcidin levels can distinguish anemia of chronic disease from iron deficiency anemia in a cross-sectional study of patients with hidradenitis suppurativa", "https://doi.org/10.1016/j.jaad.2021.03.090"], ["Dataset", "https://doi.org/10.17632/9x4n84cxxw.1"]], "8": [["Multiple micronutrient status and predictors of anemia in young children aged 12-23 months living in New Delhi, India", "https://doi.org/10.1371/journal.pone.0209564"]], "9": [["Prevalence and causes of anaemia in children aged 6–23 months in rural Qinghai, China: findings from a cross-sectional study (reference article)", "https://doi.org/10.1136/bmjopen-2019-031021"]], "10": [["CBC Benchmark Dataset for Anemia Classification and Severity Assessment", "https://github.com/deepsciencebit/CBC-Benchmark-Dataset"], ["The complex relationship between iron status and anemia in pregnant and postpartum women in India: Analysis of two Indian study cohorts of uncomplicated pregnancies (reference article)", "https://doi.org/10.1002/ajh.27059"], ["The prevalence of anemia during pregnancy and its correlates vary by trimester and hemoglobin assessment method in Eastern Maharashtra, India (reference article)", "https://doi.org/10.1111/mcn.13684"]], "11": [["Vitamin B12 deficiency and neuropsychiatric symptoms in Lebanon: A cross-sectional study of vegans, vegetarians, and omnivores", "https://doi.org/10.1371/journal.pone.0297976"]], "12": [["Prevalence and correlates of anemia among adolescents in Nepal: Findings from a nationally representative cross-sectional survey (reference article)", "https://doi.org/10.1371/journal.pone.0208878"]], "13": [["Complete Blood Count Anemia Diagnosis (candidate dataset match)", "https://doi.org/10.17632/dy9mfjchm7.1"], ["PRAYAS: individual patient data meta-analysis database for Pooled Research and Analysis for Yielding Anemia-free Solutions in India (reference article)", "https://doi.org/10.3389/fpubh.2025.1696787"]], "14": [["Raw Hematological Dataset for Anemia Analysis and Classification", "https://doi.org/10.17632/tnswkb4bt8.1"]], "15": [["AnaDetect: An extensive dataset for advancing anemia detection, diagnostic methods, and predictive analytics in healthcare", "https://doi.org/10.1016/j.dib.2024.111195"], ["Pediatric Anemia Dataset: Hematological Indicators and Diagnostic Classification", "https://doi.org/10.17632/y7v7ff3wpj.1"]]};
const refs = [["WHO hemoglobin guideline (2024)", "https://www.who.int/publications/i/item/9789240088542"], ["CDC NHANES", "https://www.cdc.gov/nchs/nhanes/"], ["CatBoost", "https://catboost.ai/docs/"], ["Scikit-learn", "https://scikit-learn.org/"], ["FastAPI", "https://fastapi.tiangolo.com/"], ["Supabase", "https://supabase.com/docs"]];
function Table({headers,rows}:{headers:string[],rows:string[][]}){return <div className="table-scroll"><table><thead><tr>{headers.map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>{rows.map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j}>{v}</td>)}</tr>)}</tbody></table></div>}
export default function About(){return <div className="about-science"><section className="about-hero"><p>SCIENCE · TECHNOLOGY · METHODOLOGY</p><h1>About AnemoScan</h1><p>Advanced Anemia Screening &amp; Assessment</p><div className="about-stats" style={{gridTemplateColumns:"repeat(auto-fit, minmax(120px, 1fr))"}}>{[['17','Research inventory'],['1','Deployed ML model'],['6','Core CBC parameters']].map(([v,l])=><div key={l}><strong>{v}</strong><span>{l}</span></div>)}</div></section><p className="about-intro">Explore the scientific foundations, development workflow and interpretation of AnemoScan. Select any section to expand.</p>{sections.map(([id,title,blocks])=><details className="about-section" key={id} open={id==='01'?true:undefined}><summary><span>{id}</span>{title}</summary><div className="about-body">{blocks.map(([heading,points])=><section className="about-topic" key={heading}><h3 style={{margin:"0 0 8px"}}>{heading}</h3><ul style={{paddingLeft:22,margin:"0 0 8px",lineHeight:1.65}}>{points.map(point=><li key={point} style={{marginBottom:6}}>{point}</li>)}</ul></section>)}{id==='03'&&<Table headers={['Abbreviation','Parameter','Unit','Significance']} rows={cbc}/>}{id==='04'&&<div className="table-scroll"><table><thead><tr><th>ID</th><th>Dataset</th><th>Publication / source</th><th>Role</th></tr></thead><tbody>{datasets.map((n,i)=><tr key={i}><td>{'DS'+String(i+1).padStart(2,'0')}</td><td>{n}</td><td>{datasetSources[i]?<ul style={{paddingLeft:18,margin:0}}>{datasetSources[i].map(([label,url])=><li key={url}><a href={url} target="_blank" rel="noopener noreferrer">{label}</a></li>)}</ul>:'MSV_dataset.csv — original publication and repository not identified'}</td><td>{i===1?'Deployed model':i===5?'Population comparison':i===6?'Population comparison':'Research inventory'}</td></tr>)}</tbody></table></div>}{id==='10'&&<div className="about-flow">{['Web / Android interface','Input validation','Clinical rules + trained CatBoost','Integrated screening results','Reports / history / statistical comparisons'].map(t=><div key={t}>{t}</div>)}</div>}</div></details>)}<details className="about-section"><summary><span>12</span>Scientific references</summary><div className="about-body"><ul style={{paddingLeft:22}}>{refs.map(([l,u])=><li key={u} style={{marginBottom:8}}><a href={u} target="_blank" rel="noopener noreferrer">{l}</a></li>)}</ul><p>Original dataset publications and experiment reports should be consulted for complete provenance.</p></div></details></div>}
