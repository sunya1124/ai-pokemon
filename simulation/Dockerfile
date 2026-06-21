FROM gcr.io/kaggle-images/python:latest

RUN python -m pip install \
    kaggle \
    kaggle-environments \
    pandas \
    tqdm \
    nbconvert \
    nbformat

WORKDIR /work
COPY cg/ /work/data/sample_submission/cg/
COPY agents/ /work/agents/
COPY run_battle.py /work/run_battle.py

CMD ["python", "run_battle.py"]
