set -eu
cd '/user/LR1516_repeat'
'/user/.user_venvs/py3.11/bin/python3' -m pip install -q 'diffusers==0.32.2' 'transformers==4.57.6'
'/user/.user_venvs/py3.11/bin/python3' -c 'import torchvision' || '/user/.user_venvs/py3.11/bin/python3' -m pip install -q --no-deps --index-url https://download.pytorch.org/whl/cpu 'torchvision==0.19.1+cpu'
'/user/.user_venvs/py3.11/bin/python3' lr1516_variant2.py repeat --passport passport_run.json --out repeat_classmate.json
