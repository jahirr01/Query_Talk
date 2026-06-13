from database_utils import DatabaseManager


def run_examples():
    # Example using the college database - only analytics
    db = DatabaseManager('college.db')
    db.connect()

    print('\n== Creating analytics views ==')
    db.create_analytics_views()

    print('\n== Department analytics ==')
    dept_stats = db.get_department_analytics()
    for row in dept_stats:
        print(row)

    db.disconnect()


if __name__ == '__main__':
    run_examples()
