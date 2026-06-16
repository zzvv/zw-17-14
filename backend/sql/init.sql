CREATE DATABASE IF NOT EXISTS property_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE property_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    real_name VARCHAR(50),
    phone VARCHAR(20),
    role ENUM('admin','manager','staff','owner') DEFAULT 'staff',
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS communities (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    address VARCHAR(255),
    total_buildings INT DEFAULT 0,
    total_houses INT DEFAULT 0,
    manager_name VARCHAR(50),
    manager_phone VARCHAR(20),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS buildings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    community_id INT NOT NULL,
    name VARCHAR(50) NOT NULL,
    unit_count INT DEFAULT 1,
    floors INT DEFAULT 1,
    houses_per_floor INT DEFAULT 4,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (community_id) REFERENCES communities(id)
);

CREATE TABLE IF NOT EXISTS houses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    community_id INT NOT NULL,
    building_id INT NOT NULL,
    unit_no VARCHAR(20) NOT NULL,
    floor INT NOT NULL,
    room_no VARCHAR(20) NOT NULL,
    area_sqm DECIMAL(10,2) DEFAULT 0,
    owner_name VARCHAR(50),
    owner_phone VARCHAR(20),
    owner_id_card VARCHAR(30),
    is_occupied BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (community_id) REFERENCES communities(id),
    FOREIGN KEY (building_id) REFERENCES buildings(id)
);

CREATE TABLE IF NOT EXISTS fee_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    fee_type VARCHAR(30) NOT NULL,
    unit_price DECIMAL(10,2) DEFAULT 0,
    unit VARCHAR(20) DEFAULT '月',
    billing_cycle VARCHAR(20) DEFAULT 'monthly',
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bill_no VARCHAR(50) NOT NULL UNIQUE,
    community_id INT NOT NULL,
    house_id INT NOT NULL,
    fee_item_id INT NOT NULL,
    period_start DATETIME NOT NULL,
    period_end DATETIME NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    paid_amount DECIMAL(10,2) DEFAULT 0,
    late_fee DECIMAL(10,2) DEFAULT 0,
    status ENUM('unpaid','paid','overdue') DEFAULT 'unpaid',
    due_date DATETIME NOT NULL,
    paid_at DATETIME,
    remark TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (community_id) REFERENCES communities(id),
    FOREIGN KEY (house_id) REFERENCES houses(id),
    FOREIGN KEY (fee_item_id) REFERENCES fee_items(id)
);

CREATE TABLE IF NOT EXISTS repair_orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_no VARCHAR(50) NOT NULL UNIQUE,
    community_id INT NOT NULL,
    house_id INT NOT NULL,
    reporter_name VARCHAR(50),
    reporter_phone VARCHAR(20),
    category VARCHAR(50),
    description TEXT NOT NULL,
    images TEXT,
    status ENUM('pending','assigned','processing','completed','closed') DEFAULT 'pending',
    assignee_id INT,
    estimated_cost DECIMAL(10,2) DEFAULT 0,
    actual_cost DECIMAL(10,2) DEFAULT 0,
    completed_at DATETIME,
    rating INT,
    feedback TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (community_id) REFERENCES communities(id),
    FOREIGN KEY (house_id) REFERENCES houses(id),
    FOREIGN KEY (assignee_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS repair_photos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    repair_order_id INT NOT NULL,
    photo_url VARCHAR(500) NOT NULL,
    photo_type VARCHAR(20) DEFAULT 'scene',
    uploaded_by INT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (repair_order_id) REFERENCES repair_orders(id) ON DELETE CASCADE,
    FOREIGN KEY (uploaded_by) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS repair_status_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    repair_order_id INT NOT NULL,
    old_status ENUM('pending','assigned','processing','completed','closed'),
    new_status ENUM('pending','assigned','processing','completed','closed') NOT NULL,
    operator_id INT,
    remark VARCHAR(500),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (repair_order_id) REFERENCES repair_orders(id) ON DELETE CASCADE,
    FOREIGN KEY (operator_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS repair_materials (
    id INT AUTO_INCREMENT PRIMARY KEY,
    repair_order_id INT NOT NULL,
    material_name VARCHAR(100) NOT NULL,
    quantity INT DEFAULT 1,
    unit_price DECIMAL(10,2) DEFAULT 0,
    total_price DECIMAL(10,2) DEFAULT 0,
    remark VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (repair_order_id) REFERENCES repair_orders(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS repair_labors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    repair_order_id INT NOT NULL,
    worker_name VARCHAR(50) NOT NULL,
    work_type VARCHAR(50),
    work_hours DECIMAL(5,2) DEFAULT 0,
    hourly_rate DECIMAL(10,2) DEFAULT 0,
    total_price DECIMAL(10,2) DEFAULT 0,
    remark VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (repair_order_id) REFERENCES repair_orders(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS announcements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    community_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    is_top BOOLEAN DEFAULT FALSE,
    view_count INT DEFAULT 0,
    publish_at DATETIME,
    expire_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (community_id) REFERENCES communities(id)
);

CREATE TABLE IF NOT EXISTS visitors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    community_id INT NOT NULL,
    house_id INT NOT NULL,
    visitor_name VARCHAR(50) NOT NULL,
    visitor_phone VARCHAR(20),
    visitor_id_card VARCHAR(30),
    visit_date DATETIME NOT NULL,
    visit_purpose VARCHAR(100),
    status ENUM('pending','approved','rejected','checked_in','checked_out') DEFAULT 'pending',
    checked_in_at DATETIME,
    checked_out_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (community_id) REFERENCES communities(id),
    FOREIGN KEY (house_id) REFERENCES houses(id)
);

INSERT INTO users (username, password_hash, real_name, phone, role) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VTtYA.qGZvKG6G', '系统管理员', '13800138000', 'admin'),
('manager1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VTtYA.qGZvKG6G', '物业经理', '13800138001', 'manager'),
('staff1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VTtYA.qGZvKG6G', '客服小王', '13800138002', 'staff');

INSERT INTO communities (name, address, total_buildings, total_houses, manager_name, manager_phone) VALUES
('阳光花园', '阳光大道88号', 8, 256, '张经理', '13800138010'),
('锦绣家园', '锦绣路168号', 12, 480, '李经理', '13800138011');

INSERT INTO buildings (community_id, name, unit_count, floors, houses_per_floor) VALUES
(1, '1号楼', 2, 18, 4),
(1, '2号楼', 2, 18, 4),
(1, '3号楼', 2, 16, 4),
(2, 'A栋', 3, 22, 6),
(2, 'B栋', 3, 22, 6);

INSERT INTO houses (community_id, building_id, unit_no, floor, room_no, area_sqm, owner_name, owner_phone, is_occupied) VALUES
(1, 1, '1单元', 3, '301', 89.5, '张三', '13900000001', TRUE),
(1, 1, '1单元', 5, '502', 120.0, '李四', '13900000002', TRUE),
(1, 1, '2单元', 8, '801', 98.0, '王五', '13900000003', TRUE),
(1, 2, '1单元', 2, '201', 89.5, '赵六', '13900000004', TRUE),
(1, 2, '2单元', 10, '1002', 135.0, '钱七', '13900000005', TRUE),
(2, 4, '1单元', 5, '501', 110.0, '孙八', '13900000006', TRUE),
(2, 4, '2单元', 12, '1202', 145.0, '周九', '13900000007', TRUE),
(2, 5, '3单元', 8, '803', 88.0, '吴十', '13900000008', FALSE);

INSERT INTO fee_items (name, fee_type, unit_price, unit, billing_cycle) VALUES
('物业管理费', 'property', 2.5, '平米/月', 'monthly'),
('停车费', 'parking', 300.0, '月', 'monthly'),
('水费', 'water', 3.5, '吨', 'monthly'),
('电费', 'electricity', 0.6, '度', 'monthly'),
('垃圾清运费', 'garbage', 15.0, '月', 'monthly');

INSERT INTO bills (bill_no, community_id, house_id, fee_item_id, period_start, period_end, amount, due_date, status) VALUES
('ZD202406010001', 1, 1, 1, '2024-06-01', '2024-06-30', 223.75, '2024-06-30', 'unpaid'),
('ZD202406010002', 1, 2, 1, '2024-06-01', '2024-06-30', 300.00, '2024-06-30', 'unpaid'),
('ZD202406010003', 1, 3, 1, '2024-06-01', '2024-06-30', 245.00, '2024-06-30', 'paid'),
('ZD202406010004', 1, 4, 1, '2024-06-01', '2024-06-30', 223.75, '2024-06-30', 'unpaid'),
('ZD202406010005', 2, 6, 1, '2024-06-01', '2024-06-30', 275.00, '2024-06-30', 'unpaid');

INSERT INTO repair_orders (order_no, community_id, house_id, reporter_name, reporter_phone, category, description, status) VALUES
('BX202406010001', 1, 1, '张三', '13900000001', '水电', '厨房水龙头漏水', 'pending'),
('BX202406010002', 1, 2, '李四', '13900000002', '门窗', '阳台门锁坏了', 'assigned'),
('BX202406010003', 2, 6, '孙八', '13900000006', '墙面', '客厅墙面有裂缝', 'completed');

INSERT INTO announcements (community_id, title, content, is_top) VALUES
(1, '关于端午节放假期间物业值班安排的通知', '各位业主：端午节期间物业服务中心正常值班，维修热线24小时开通。', TRUE),
(1, '电梯维护保养公告', '6月15日上午9:00-11:00对1号楼电梯进行保养，请业主合理安排出行。', FALSE),
(2, '垃圾分类投放点调整通知', '自6月10日起，B栋垃圾分类投放点调整至地下车库入口处。', FALSE);

INSERT INTO visitors (community_id, house_id, visitor_name, visitor_phone, visit_date, visit_purpose, status) VALUES
(1, 1, '张小明', '13800139001', '2024-06-08 14:00:00', '探亲', 'approved'),
(1, 2, '李小红', '13800139002', '2024-06-08 16:00:00', '送货', 'pending'),
(2, 6, '王师傅', '13800139003', '2024-06-08 10:00:00', '维修', 'checked_in');
