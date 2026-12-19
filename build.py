#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CELLENIQUE Unified Multi-Branch Static Site Generator CLI entrypoint.

Examples:
  python3 build.py --all
  python3 build.py --branch sanbon
  python3 build.py --branch bangbae
"""
from scripts.generator.build_site import main

if __name__ == '__main__':
    main()
