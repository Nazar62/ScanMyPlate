import sqlalchemy as sa
engine = sa.create_engine('postgresql://postgres.jwectprdgcdjuzexwzox:yn1nZmCGJjKAIM@aws-1-eu-west-1.pooler.supabase.com:5432/postgres')
with engine.connect() as conn:
    print("Tables:", sa.inspect(engine).get_table_names())
    conn.execute(sa.text('DROP TABLE IF EXISTS alembic_version CASCADE;'))
    conn.execute(sa.text('DROP TABLE IF EXISTS users CASCADE;'))
    conn.execute(sa.text('DROP TABLE IF EXISTS food_items CASCADE;'))
    conn.execute(sa.text('DROP TABLE IF EXISTS meal_logs CASCADE;'))
    conn.commit()
