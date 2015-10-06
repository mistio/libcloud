#!/bin/bash
pip install -e /mist.core/src/libcloud
pip install -e /mist.core/src/mist.io
pip install -e /mist.core

cloudpy  /mist.core/src/mist/core/shell_hub_worker.py server
