import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[3]))

from shared.pipeline.reten001 import run

if __name__ == "__main__":
    result = run(case_id="dp-saas-001", vertical="b2b-saas", score_schema="saas")
    print(result)
