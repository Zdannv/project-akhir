# Uji coba LLM sebagai re-ranker

Model `openai/gpt-oss-120b`, sampel 132 lowongan LinkedIn (maks. 20 per profesi, seed 42); 72 dinilai, 60 tanpa jawaban LLM yang valid. Profesi benar ada di 10 kandidat teratas pada 68 lowongan yang dinilai (94,4%); itu batas atas yang bisa diperbaiki LLM. Token: 110,428 masuk, 95,047 keluar.

| Peringkat | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|---:|
| hybrid | 40,3% (29,7%–51,8%) | 79,2% | 86,1% | 0,610 (0,532–0,688) | acuan | acuan | acuan |
| llm | 36,1% (26,0%–47,6%) | 72,2% | 79,2% | 0,564 (0,483–0,647) | 0,629 | 0,180 | 0,079 |
| fusi | 41,7% (31,0%–53,2%) | 72,2% | 84,7% | 0,597 (0,518–0,678) | 1,000 | 0,125 | 0,073 |

| Profesi | n | Hit@1 hybrid | Hit@1 LLM |
|---|---:|---:|---:|
| Data Analyst | 20 | 35,0% | 30,0% |
| Business Intelligence Developer | 20 | 30,0% | 10,0% |
| Data Engineer | 20 | 40,0% | 70,0% |
| Data Scientist | 8 | 62,5% | 37,5% |
| Machine Learning Engineer | 1 | 0,0% | 0,0% |
| AI Engineer | 1 | 100,0% | 0,0% |
| Computer Vision Engineer | 1 | 100,0% | 100,0% |
| NLP Engineer | 1 | 100,0% | 0,0% |
