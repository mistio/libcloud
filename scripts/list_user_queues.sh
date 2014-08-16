#!/bin/bash
mist_dir="."
rabbitmqctl=$mist_dir/parts/rabbitmq/sbin/rabbitmqctl

echo "List of open exchanges and subscribed queues"
echo " * one exchange per user, one queue per session"
echo " * command must be run as the user rabbitmq is running"
echo

output=`$rabbitmqctl list_bindings | sed -n 's/^mist-user_\([^:]*\):\([^ \t]*\).*mist-socket-\([0-9]*\).*/\1@\2\t\3/p' | sort`
echo "$output"
echo
echo -n "Number of exchanges (users): "
echo "$output" | cut -f1 | grep -v '^$' | uniq | wc -l
echo -n "Number of queues (sessions): "
echo "$output" | grep -v '^$' | wc -l

