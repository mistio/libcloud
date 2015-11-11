#!/bin/bash

pip install -e /mist.core/src/libcloud
pip install -e /mist.core/src/mist.io
pip install -e /mist.core

cd /mist.core
python serve.py 80
