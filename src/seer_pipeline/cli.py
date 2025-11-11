
import argparse
from .pipeline import pull_all, upload_dir_to_oracle

def main():
    parser = argparse.ArgumentParser(prog="seer-pipeline", description="SEER survey pipeline CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pull = sub.add_parser("pull-all", help="Pull data from Qualtrics and write CSVs")
    p_pull.add_argument("--survey-name", help="Exact Qualtrics survey name")
    p_pull.add_argument("--survey-id", help="Qualtrics survey id")
    p_pull.add_argument("--end-date", required=True, help="Survey end date (YYYY-MM-DD)")
    p_pull.add_argument("--outdir", help="Root output directory")

    p_up = sub.add_parser("upload-oracle", help="Upload CSVs in a directory to Oracle tables")
    p_up.add_argument("--data-dir", required=True, help="Directory with CSV outputs")
    p_up.add_argument("--if-exists", choices=["append","replace"], help="Upload mode")
    p_up.add_argument("--batch-size", type=int, help="Batch size")

    p_run = sub.add_parser("run", help="Pull + write CSVs + upload to Oracle")
    p_run.add_argument("--survey-name", help="Exact Qualtrics survey name")
    p_run.add_argument("--survey-id", help="Qualtrics survey id")
    p_run.add_argument("--end-date", required=True, help="Survey end date (YYYY-MM-DD)")
    p_run.add_argument("--outdir", help="Root output directory")
    p_run.add_argument("--if-exists", choices=["append","replace"], help="Upload mode")
    p_run.add_argument("--batch-size", type=int, help="Batch size")

    args = parser.parse_args()
    if args.cmd == "pull-all":
        run_dir = pull_all(args.survey_name, args.survey_id, args.end_date, args.outdir)
        print(run_dir)
    elif args.cmd == "upload-oracle":
        upload_dir_to_oracle(args.data_dir, args.if_exists, args.batch_size)
    elif args.cmd == "run":
        run_dir = pull_all(args.survey_name, args.survey_id, args.end_date, args.outdir)
        upload_dir_to_oracle(run_dir, args.if_exists, args.batch_size)

if __name__ == "__main__":
    main()
