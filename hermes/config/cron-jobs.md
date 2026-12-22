# Scheduled jobs (Hermes cron)

Reference copy of the jobs running on the Ubuntu laptop. Schedules are cron expressions in the
machine's local time (America/New_York). `no_agent = yes` means the job is a plain script whose
stdout is delivered as-is (no model, no tokens).

| Job | Schedule | Script | Type | Enabled |
| --- | --- | --- | --- | --- |
| stock-forecast | `0 17 * * 1-5` | `sf_report.py` | script | yes |
| asist-news | `0 9 * * *` | `asist_news.py` | model | yes |
| asist-jobs | `10 9 * * 1-5` | `asist_jobs.py` | model | yes |
| asist-watch | `*/10 * * * *` | `asist_watch.py` | script | yes |
| asist-health | `*/10 * * * *` | `asist_healthcheck.py` | script | yes |
| asist-backup | `0 23 * * *` | `asist_backup.sh` | script | yes |
| asist-week | `0 18 * * 0` | `asist_vault_week.py` | model | yes |
| income-radar | `0 8 * * 1` | `ir_collect.py` | model | no |
| skill-audit | `30 6 * * *` | `sa_audit.py` | script | yes |
| Radar Hugging Face | `30 8 * * *` | `hf_radar.py` | model | no |
| cartera-1710 | `10 17 * * 1-5` | `pf_report.py` | script | yes |
| libro-1730 | `30 17 * * 1-5` | `tr_report.py` | script | yes |
| Oficina Miami — barrido diario | `0 8 * * *` | `buscar_oficina.py` | script | yes |
| Leads del chat del portfolio | `0 9 * * *` | `leads_digest.py` | script | yes |
| Radar diario de empleo Android (Miami) | `0 8 * * *` | `job_radar.py` | script | yes |
| Radar SAM.gov licitaciones software | `5 8 * * *` | `sam_radar.py` | script | yes |

The full job definitions (prompts, delivery targets, ids) live in `~/.hermes/cron/jobs.json` on
the laptop; they were not copied here because the prompts reference personal context.
