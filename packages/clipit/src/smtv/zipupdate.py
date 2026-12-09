"""`python -m smtv.zipupdate swap …`: how a 0.2.x Windows ZIP asks the new program to replace its files; the same as
`python -m clipit.zipupdate` (the new program's own copy of this file runs it)."""
import sys

from clipit.zipupdate import main

if __name__ == "__main__":
    sys.exit(main())
