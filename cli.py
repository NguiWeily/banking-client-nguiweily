"""Command-line tool to interact with the Side Quest mock API."""
import argparse
import os
import json
import sys
from decimal import Decimal, InvalidOperation
from transfer_client import TransferClient, TransferRequest, TransferError

def parse_args():
    p = argparse.ArgumentParser(prog='sidequest-cli', description='SideQuest CLI')
    sub = p.add_subparsers(dest='cmd', required=True)

    t = sub.add_parser('transfer', help='Perform a transfer')
    t.add_argument('--from', dest='from_acc', required=True, help='From account e.g. ACC1000')
    t.add_argument('--to', dest='to_acc', required=True, help='To account e.g. ACC1001')
    t.add_argument('--amount', dest='amount', required=True, help='Amount to transfer')
    t.add_argument('--server', dest='server', default=os.getenv('SIDEQUEST_SERVER'), help='Server base URL')
    t.add_argument('--api-key', dest='api_key', default=os.getenv('SIDEQUEST_API_KEY'), help='API key or token')
    return p.parse_args()

def main(argv=None):
    args = parse_args()
    if args.cmd == 'transfer':
        try:
            amt = Decimal(args.amount)
            if amt <= 0:
                raise ValueError('Amount must be > 0')
        except (InvalidOperation, ValueError) as e:
            print(json.dumps({'status': 'ERROR', 'message': f'Invalid amount: {e}'}))
            sys.exit(2)
        client = TransferClient(base_url=args.server or None, api_key=args.api_key)
        req = TransferRequest(from_account=args.from_acc, to_account=args.to_acc, amount=float(amt))
        try:
            resp = client.transfer(req)
            print(json.dumps({'status': 'OK', 'response': resp}))
            sys.exit(0)
        except TransferError as e:
            print(json.dumps({'status': 'ERROR', 'message': str(e)}))
            sys.exit(1)

if __name__ == '__main__':
    main()
