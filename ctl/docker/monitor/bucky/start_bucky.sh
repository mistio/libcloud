#!/bin/bash

pip install -e /mist.monitor/src/bucky
pip install -e /mist.monitor

python /mist.monitor/src/bucky/bucky.py /bucky_conf.py
