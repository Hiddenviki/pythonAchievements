-- ============================================
-- Заполнение данными для красивого показа
-- ============================================

-- 1. Очистка старых данных
TRUNCATE TABLE user_achievements, achievement_translations, achievements, users RESTART IDENTITY CASCADE;

-- 2. Создание 5 пользователей
INSERT INTO users (username, language) VALUES
    ('alice', 'en'),
    ('bob', 'ru'),
    ('charlie', 'en'),
    ('diana', 'ru'),
    ('eve', 'en')
ON CONFLICT (username) DO NOTHING;

-- 3. Создание 10 основных достижений
INSERT INTO achievements (name, points, description) VALUES
    ('zero_bug_production', 500, 'No bugs reported for 6 months'),
    ('architect_legend', 300, 'Design and implement 5 microservices'),
    ('database_master', 200, 'Optimize 100 SQL queries'),
    ('devops_expert', 250, 'Reduce deployment time by 80%'),
    ('technical_writer', 100, 'Create 50 technical articles'),
    ('open_source_contributor', 150, 'Make 20 contributions to open source'),
    ('innovation_award', 400, 'Implement breakthrough feature used by 1000+ users'),
    ('team_lead_ready', 180, 'Successfully lead 5 sprint cycles'),
    ('legacy_master', 220, 'Migrate legacy system to modern stack'),
    ('api_designer', 90, 'Design 15 RESTful APIs with OpenAPI specs')
ON CONFLICT (name) DO UPDATE SET
    points = EXCLUDED.points,
    description = EXCLUDED.description;

-- 4. Создание дополнительных достижений для streak (по одному на каждый день)
INSERT INTO achievements (name, points, description) VALUES
    ('daily_login_1', 10, 'Login 1 day in a row'),
    ('daily_login_2', 10, 'Login 2 days in a row'),
    ('daily_login_3', 10, 'Login 3 days in a row'),
    ('daily_login_4', 10, 'Login 4 days in a row'),
    ('daily_login_5', 10, 'Login 5 days in a row'),
    ('daily_login_6', 10, 'Login 6 days in a row'),
    ('daily_login_7', 10, 'Login 7 days in a row'),
    ('daily_login_8', 10, 'Login 8 days in a row'),
    ('daily_login_9', 10, 'Login 9 days in a row'),
    ('daily_login_10', 10, 'Login 10 days in a row'),
    ('daily_login_14', 20, 'Login 14 days in a row'),
    ('daily_login_30', 50, 'Login 30 days in a row')
ON CONFLICT (name) DO NOTHING;

-- 5. Добавление русских переводов для основных достижений
INSERT INTO achievement_translations (achievement_id, language, name, description)
SELECT
    a.id,
    'ru',
    CASE a.name
        WHEN 'zero_bug_production' THEN 'Ноль багов'
        WHEN 'architect_legend' THEN 'Легенда архитектуры'
        WHEN 'database_master' THEN 'Мастер баз данных'
        WHEN 'devops_expert' THEN 'Эксперт DevOps'
        WHEN 'technical_writer' THEN 'Технический писатель'
        WHEN 'open_source_contributor' THEN 'Контрибьютор Open Source'
        WHEN 'innovation_award' THEN 'Премия за инновации'
        WHEN 'team_lead_ready' THEN 'Готов к роли Team Lead'
        WHEN 'legacy_master' THEN 'Мастер легаси'
        WHEN 'api_designer' THEN 'API дизайнер'
        ELSE 'Неизвестное достижение'
    END,
    CASE a.name
        WHEN 'zero_bug_production' THEN 'Нет багов в продакшене в течение 6 месяцев'
        WHEN 'architect_legend' THEN 'Спроектировать и внедрить 5 микросервисов'
        WHEN 'database_master' THEN 'Оптимизировать 100 SQL запросов'
        WHEN 'devops_expert' THEN 'Сократить время развертывания на 80%'
        WHEN 'technical_writer' THEN 'Создать 50 технических статей'
        WHEN 'open_source_contributor' THEN 'Сделать 20 контрибьюций в open source'
        WHEN 'innovation_award' THEN 'Внедрить прорывную фичу для 1000+ пользователей'
        WHEN 'team_lead_ready' THEN 'Успешно провести 5 спринтов как лидер'
        WHEN 'legacy_master' THEN 'Мигрировать легаси систему на современный стек'
        WHEN 'api_designer' THEN 'Спроектировать 15 RESTful API со спецификациями OpenAPI'
        ELSE 'Описание отсутствует'
    END
FROM achievements a
WHERE a.name IN ('zero_bug_production', 'architect_legend', 'database_master', 'devops_expert',
                  'technical_writer', 'open_source_contributor', 'innovation_award',
                  'team_lead_ready', 'legacy_master', 'api_designer')
ON CONFLICT (achievement_id, language) DO UPDATE SET
    name = EXCLUDED.name,
    description = EXCLUDED.description;

-- ============================================
-- ГЕНЕРАЦИЯ STREAK АКТИВНОСТИ (7+ дней)
-- ============================================

-- Функция для генерации streak достижений для пользователя
DO $$
DECLARE
    user_record RECORD;
    day_offset INTEGER;
    streak_days INTEGER;
    achievement_name TEXT;
    achievement_id_val INTEGER;
    awarded_date TIMESTAMP;
BEGIN
    -- Для каждого пользователя создаем streak разной длины
    FOR user_record IN
        SELECT id, username FROM users WHERE username IN ('alice', 'bob', 'charlie')
    LOOP
        -- Определяем длину streak для пользователя
        CASE user_record.username
            WHEN 'alice' THEN streak_days := 14;  -- 14 дней streak
            WHEN 'bob' THEN streak_days := 10;     -- 10 дней streak
            WHEN 'charlie' THEN streak_days := 7;  -- ровно 7 дней streak
            ELSE streak_days := 0;
        END CASE;

        -- Если streak_days > 0, создаем достижения для каждого дня
        IF streak_days > 0 THEN
            FOR day_offset IN 0..(streak_days - 1)
            LOOP
                -- Дата: streak_days дней назад + offset
                awarded_date := NOW() - (streak_days - day_offset - 1) * INTERVAL '1 day';

                -- Выбираем достижение для этого дня
                -- Для первых 7 дней используем daily_login_X
                IF day_offset < 7 THEN
                    achievement_name := 'daily_login_' || (day_offset + 1);
                ELSE
                    -- Для дней >7 используем разные достижения
                    CASE day_offset
                        WHEN 7 THEN achievement_name := 'daily_login_8';
                        WHEN 8 THEN achievement_name := 'daily_login_9';
                        WHEN 9 THEN achievement_name := 'daily_login_10';
                        WHEN 10 THEN achievement_name := 'daily_login_14';
                        WHEN 13 THEN achievement_name := 'daily_login_14';
                        ELSE achievement_name := 'technical_writer'; -- fallback
                    END CASE;
                END IF;

                -- Получаем ID достижения
                SELECT id INTO achievement_id_val FROM achievements WHERE name = achievement_name;

                -- Если достижение существует, выдаем его
                IF achievement_id_val IS NOT NULL THEN
                    INSERT INTO user_achievements (user_id, achievement_id, awarded_at)
                    VALUES (user_record.id, achievement_id_val, awarded_date)
                    ON CONFLICT (user_id, achievement_id) DO NOTHING;
                END IF;
            END LOOP;

            RAISE NOTICE 'Пользователю % выдан streak на % дней', user_record.username, streak_days;
        END IF;
    END LOOP;
END $$;

-- ============================================
-- ДОПОЛНИТЕЛЬНЫЕ СЛУЧАЙНЫЕ ДОСТИЖЕНИЯ
-- ============================================

-- 6. Выдача случайных достижений пользователям
INSERT INTO user_achievements (user_id, achievement_id, awarded_at)
SELECT
    u.id,
    a.id,
    NOW() - (random() * interval '90 days')
FROM users u
CROSS JOIN achievements a
WHERE
    a.name IN ('zero_bug_production', 'architect_legend', 'database_master', 'devops_expert',
               'technical_writer', 'open_source_contributor', 'innovation_award',
               'team_lead_ready', 'legacy_master', 'api_designer')
    AND random() < 0.4 -- 40% шанс на каждое достижение
ON CONFLICT (user_id, achievement_id) DO NOTHING;

-- 7. Специальные достижения для разнообразия
INSERT INTO user_achievements (user_id, achievement_id, awarded_at)
VALUES
    -- Alice: DevOps эксперт + 14-дневный streak уже выдан выше
    ((SELECT id FROM users WHERE username = 'alice'),
     (SELECT id FROM achievements WHERE name = 'devops_expert'),
     NOW() - interval '15 days'),

    -- Bob: Мастер БД + 10-дневный streak
    ((SELECT id FROM users WHERE username = 'bob'),
     (SELECT id FROM achievements WHERE name = 'database_master'),
     NOW() - interval '30 days'),

    -- Charlie: Архитектор + 7-дневный streak
    ((SELECT id FROM users WHERE username = 'charlie'),
     (SELECT id FROM achievements WHERE name = 'architect_legend'),
     NOW() - interval '7 days'),

    -- Diana: API дизайнер (без streak)
    ((SELECT id FROM users WHERE username = 'diana'),
     (SELECT id FROM achievements WHERE name = 'api_designer'),
     NOW() - interval '45 days'),

    -- Diana: дополнительное достижение
    ((SELECT id FROM users WHERE username = 'diana'),
     (SELECT id FROM achievements WHERE name = 'technical_writer'),
     NOW() - interval '20 days'),

    -- Eve: Ноль багов (без streak, но много очков)
    ((SELECT id FROM users WHERE username = 'eve'),
     (SELECT id FROM achievements WHERE name = 'zero_bug_production'),
     NOW() - interval '60 days'),

    -- Eve: дополнительные достижения для лидерства
    ((SELECT id FROM users WHERE username = 'eve'),
     (SELECT id FROM achievements WHERE name = 'innovation_award'),
     NOW() - interval '45 days'),

    ((SELECT id FROM users WHERE username = 'eve'),
     (SELECT id FROM achievements WHERE name = 'legacy_master'),
     NOW() - interval '30 days')
ON CONFLICT (user_id, achievement_id) DO NOTHING;

-- 8. Статистика после заполнения
SELECT
    'Пользователи:' as "Тип",
    COUNT(*) as "Количество"
FROM users
UNION ALL
SELECT
    'Всего достижений:',
    COUNT(*)
FROM achievements
UNION ALL
SELECT
    'Основных достижений:',
    COUNT(*)
FROM achievements
WHERE name IN ('zero_bug_production', 'architect_legend', 'database_master', 'devops_expert',
               'technical_writer', 'open_source_contributor', 'innovation_award',
               'team_lead_ready', 'legacy_master', 'api_designer')
UNION ALL
SELECT
    'Достижений для streak:',
    COUNT(*)
FROM achievements
WHERE name LIKE 'daily_login_%'
UNION ALL
SELECT
    'Русских переводов:',
    COUNT(*)
FROM achievement_translations
WHERE language = 'ru'
UNION ALL
SELECT
    'Выданных достижений:',
    COUNT(*)
FROM user_achievements;

-- 9. Детальный отчет по достижениям сотрудников
SELECT
    u.username,
    u.language,
    COUNT(ua.id) as total_achievements,
    SUM(a.points) as total_points,
    string_agg(DISTINCT a.name, ', ' ORDER BY a.name) as achievements_list
FROM users u
LEFT JOIN user_achievements ua ON u.id = ua.user_id
LEFT JOIN achievements a ON ua.achievement_id = a.id
GROUP BY u.id, u.username, u.language
ORDER BY total_points DESC NULLS LAST;

-- 10. Специальный отчет по STREAK активности
SELECT
    u.username,
    COUNT(DISTINCT DATE(ua.awarded_at)) as active_days,
    MIN(DATE(ua.awarded_at)) as first_active_day,
    MAX(DATE(ua.awarded_at)) as last_active_day,
    CASE
        WHEN COUNT(DISTINCT DATE(ua.awarded_at)) >= 7 THEN ' Has 7+ day streak'
        ELSE ' No 7-day streak'
    END as streak_status
FROM users u
LEFT JOIN user_achievements ua ON u.id = ua.user_id
GROUP BY u.id, u.username
ORDER BY active_days DESC;

-- 11. Проверка users_streak_7_days (должны быть alice, bob, charlie)
SELECT
    u.id,
    u.username
FROM users u
WHERE (
    SELECT COUNT(DISTINCT DATE(ua.awarded_at))
    FROM user_achievements ua
    WHERE ua.user_id = u.id
      AND ua.awarded_at >= NOW() - INTERVAL '30 days'
) >= 7
ORDER BY u.username;