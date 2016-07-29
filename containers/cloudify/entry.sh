#!/bin/bash

export PYTHONPATH=$PYTHONPATH:/venv/lib/python2.7/site-packages/plugin/

echo /venv/bin/python /execute_workflow.py $PARAMS
/venv/bin/python /execute_workflow.py $PARAMS
