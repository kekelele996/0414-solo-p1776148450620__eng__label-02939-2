-- 正常数据表（验证迁移成功）
CREATE TABLE employees (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    email VARCHAR(100),
    department VARCHAR(50),
    salary DECIMAL(10, 2),
    hire_date DATE,
    is_active TINYINT(1) DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO employees (name, email, department, salary, hire_date, is_active) VALUES
('张三', 'zhangsan@example.com', '技术部', 15000.00, '2022-03-15', 1),
('李四', 'lisi@example.com', '产品部', 12000.50, '2021-07-01', 1),
('王五', 'wangwu@example.com', '技术部', 18000.00, '2020-11-20', 1),
('赵六', 'zhaoliu@example.com', '市场部', 11000.00, '2023-01-10', 0),
('孙七', 'sunqi@example.com', '技术部', 20000.00, '2019-06-05', 1);

-- 特殊数据表（验证边界情况）
CREATE TABLE problematic_data (
    id INT PRIMARY KEY AUTO_INCREMENT,
    content TEXT,
    big_value DECIMAL(30, 10),
    nullable_col VARCHAR(100) DEFAULT NULL,
    special_chars VARCHAR(255)
);

INSERT INTO problematic_data (content, big_value, nullable_col, special_chars) VALUES
('正常文本', 123.45, '有值', 'hello'),
(REPEAT('长文本测试', 200), 99999999999999999999.1234567890, NULL, 'it''s a "test" \\ backslash'),
(NULL, NULL, NULL, NULL),
('emoji测试', 0.00, '', '<script>alert(1)</script>'),
('中文English混合123', -99999.99, 'last', '特殊字符!@#$%^&*()');
