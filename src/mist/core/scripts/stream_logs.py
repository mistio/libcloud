import argparse

from mist.core.helpers import subscribe_log_events_raw


def main():
    parser = argparse.ArgumentParser(
        description="Subscribe to rabbitmq 'events' exchange "
                    "and watch logs in real time."
    )
    parser.add_argument(
        'routing_key', nargs='*',
        help="Specify routing keys to listen for. Events are routed with a key "
             "in the form of 'email:type:action:error'. Special character ':' "
             "delimits routing key words, '*' matches any single word, whereas "
             "'#' matches zero or more words. So '#:true' and '*:*:*:true' "
             "match all events with error status. Multiple routing keys can be "
             "provided and any event matching any of them will be displayed."
    )
    args = parser.parse_args()
    if args.routing_key:
        routing_keys = [routing_key.lower().replace('.', '^').replace(':', '.')
                        for routing_key in args.routing_key]
    else:
        routing_keys = ['#']
    subscribe_log_events_raw(routing_keys=routing_keys)


if __name__ == "__main__":
    main()
