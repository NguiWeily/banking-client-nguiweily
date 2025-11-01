# Setup

1. Start mock server (Docker):
   docker run -d -p 8123:8123 singhacksbjb/sidequest-server:latest
2. Run transfer:
   export SIDEQUEST_SERVER=http://localhost:8123
   python cli.py transfer --from ACC1000 --to ACC1001 --amount 10.00
