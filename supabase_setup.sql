
-- 1. Создай таблицу результатов.
create table if not exists public.santa_assignments (
    giver text primary key,
    recipient text not null unique,
    created_at timestamptz not null default now()
);

-- 2. Включи RLS. Таблица не должна быть доступна напрямую из браузера.
alter table public.santa_assignments enable row level security;

-- 3. Функция создаёт случайное распределение без совпадений с самим собой.
-- Она безопасно обрабатывает одновременные первые посещения сайта.
create or replace function public.ensure_santa_draw()
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
    names text[] := array[
        'Сергей', 'Асельжан', 'Тимур', 'Карина', 'Дана', 'Алексей',
        'Дарина', 'Артур', 'Саят', 'Зияда', 'Ансар', 'Жансая'
    ];
    recipients text[];
    i integer;
    total integer;
begin
    perform pg_advisory_xact_lock(987654321);

    select count(*) into total from public.santa_assignments;
    if total = array_length(names, 1) then
        return;
    end if;

    delete from public.santa_assignments;

    loop
        select array_agg(x order by random())
        into recipients
        from unnest(names) as x;

        exit when not exists (
            select 1
            from generate_subscripts(names, 1) as s(i)
            where names[s.i] = recipients[s.i]
        );
    end loop;

    for i in 1..array_length(names, 1) loop
        insert into public.santa_assignments (giver, recipient)
        values (names[i], recipients[i]);
    end loop;
end;
$$;

-- 4. Разрешаем вызывать функцию серверному ключу Streamlit.
grant execute on function public.ensure_santa_draw() to service_role;
