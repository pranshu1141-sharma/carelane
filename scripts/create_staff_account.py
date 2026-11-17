"""Provision staff locally without passwords in shell arguments or source files."""
import argparse
import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from healthcare_ml.patient_api import staff_store, PROVIDERS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--email', required=True)
    parser.add_argument('--role', choices=['admin', 'reception'], required=True)
    parser.add_argument('--hospital')
    args = parser.parse_args()
    if args.role == 'reception' and args.hospital not in {p['hospital'] for p in PROVIDERS}:
        parser.error('Reception hospital must match an existing provider hospital.')
    password = getpass.getpass('Password (at least 12 characters): ')
    if password != getpass.getpass('Confirm password: '):
        parser.error('Passwords did not match.')
    staff_store().create_user(args.email, password, args.role, args.hospital)
    print('Staff account created. Sign in through the matching Carelane workspace.')


if __name__ == '__main__':
    main()
