import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[3]))

from shared.pipeline.reten001 import run

if __name__ == "__main__":
    result = run(case_id="dp-moda-001", vertical="ecommerce-moda")
    print(result)
