#!/usr/bin/env bash
# wait-for-it.sh

echo "Sleeping for 5 seconds to wait for service..."
sleep 5
echo "Done waiting. Starting command."

exec "$@"