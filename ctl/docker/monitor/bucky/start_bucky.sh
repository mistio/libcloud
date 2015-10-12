#!/bin/bash

pip install -e /mist.monitor/src/bucky
pip install -e /mist.monitor

python bucky.py /bucky_conf.py
