-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- 主機： 127.0.0.1
-- 產生時間： 2026-06-04 05:15:53
-- 伺服器版本： 10.4.32-MariaDB
-- PHP 版本： 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- 資料庫： `campusswap`
--

-- --------------------------------------------------------

--
-- 資料表結構 `announcements`
--

CREATE TABLE `announcements` (
  `announcement_id` int(11) NOT NULL,
  `title` varchar(255) NOT NULL,
  `content` text NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- 傾印資料表的資料 `announcements`
--

INSERT INTO `announcements` (`announcement_id`, `title`, `content`, `created_at`) VALUES
(1, '安全很重要', '交易記得在人多地方', '2026-06-04 02:46:54');

-- --------------------------------------------------------

--
-- 資料表結構 `cart`
--

CREATE TABLE `cart` (
  `cart_id` int(11) NOT NULL COMMENT '購物車唯一流水號 (主鍵)',
  `user_id` int(11) NOT NULL COMMENT '所屬使用者編號 (對應 User 表的 id)'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- 傾印資料表的資料 `cart`
--

INSERT INTO `cart` (`cart_id`, `user_id`) VALUES
(1, 3),
(2, 4);

-- --------------------------------------------------------

--
-- 資料表結構 `cart_item`
--

CREATE TABLE `cart_item` (
  `cart_item_id` int(11) NOT NULL COMMENT '明細流水號(主鍵)',
  `cart_id` int(11) NOT NULL COMMENT '所屬購物車編號(對應 Cart表的id)',
  `product_id` int(11) NOT NULL COMMENT '商品編號 (對應 Product表的id)',
  `quantity` int(11) NOT NULL DEFAULT 1 COMMENT '放入購物車的商品數量'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- 傾印資料表的資料 `cart_item`
--

INSERT INTO `cart_item` (`cart_item_id`, `cart_id`, `product_id`, `quantity`) VALUES
(5, 2, 1, 1);

-- --------------------------------------------------------

--
-- 資料表結構 `contact_message`
--

CREATE TABLE `contact_message` (
  `message_id` int(11) NOT NULL,
  `user_id` int(11) DEFAULT NULL,
  `subject` varchar(120) NOT NULL,
  `content` text NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- 資料表結構 `orders`
--

CREATE TABLE `orders` (
  `orders_id` int(11) NOT NULL COMMENT '訂單唯一流水號(主鍵)',
  `user_id` int(11) NOT NULL COMMENT '訂購人編號(對應User表的id)',
  `total_price` int(11) NOT NULL DEFAULT 0 COMMENT '訂單總金額',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp() COMMENT '訂單建立時間'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- 傾印資料表的資料 `orders`
--

INSERT INTO `orders` (`orders_id`, `user_id`, `total_price`, `created_at`) VALUES
(1, 3, 200, '2026-06-04 02:47:51'),
(2, 3, 100, '2026-06-04 02:47:56'),
(3, 4, 10, '2026-06-04 02:48:41'),
(4, 4, 100, '2026-06-04 02:48:57');

-- --------------------------------------------------------

--
-- 資料表結構 `order_item`
--

CREATE TABLE `order_item` (
  `order_item_id` int(11) NOT NULL COMMENT '訂單明細流水號(主鍵)',
  `orders_id` int(11) NOT NULL COMMENT '所屬訂單編號(對應 Order表的id)',
  `product_id` int(11) NOT NULL COMMENT '商品編號(對應Product表的id)',
  `price` int(11) NOT NULL COMMENT '購買當下的商品單價',
  `quantity` int(11) NOT NULL DEFAULT 1 COMMENT '購買數量',
  `status` varchar(50) NOT NULL DEFAULT '待付款'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- 傾印資料表的資料 `order_item`
--

INSERT INTO `order_item` (`order_item_id`, `orders_id`, `product_id`, `price`, `quantity`, `status`) VALUES
(1, 1, 5, 200, 1, '已付款'),
(2, 2, 1, 100, 1, '已付款'),
(3, 3, 4, 10, 1, '已付款'),
(4, 4, 1, 100, 1, '待付款');

-- --------------------------------------------------------

--
-- 資料表結構 `product`
--

CREATE TABLE `product` (
  `product_id` int(11) NOT NULL COMMENT '商品唯一流水號 (主鍵)',
  `name` varchar(100) NOT NULL COMMENT '商品名稱',
  `description` text DEFAULT NULL COMMENT '商品詳細描述',
  `price` int(11) NOT NULL DEFAULT 0 COMMENT '商品單價 (元)',
  `stock` int(11) NOT NULL DEFAULT 0 COMMENT '商品庫存數量',
  `category` varchar(60) NOT NULL,
  `course_code` varchar(50) DEFAULT '',
  `professor` varchar(100) DEFAULT '',
  `meet_location` varchar(255) DEFAULT '',
  `p_condition` varchar(50) DEFAULT '全新',
  `department` varchar(100) DEFAULT NULL,
  `user_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- 傾印資料表的資料 `product`
--

INSERT INTO `product` (`product_id`, `name`, `description`, `price`, `stock`, `category`, `course_code`, `professor`, `meet_location`, `p_condition`, `department`, `user_id`) VALUES
(1, '小被子', '可以蓋保暖', 100, 8, '生活用品', '', '', '女宿', '全新', '', 1),
(2, '耳機', '', 100, 10, '生活用品', '', '', '', '全新', '', 1),
(3, '墨鏡', '', 10, 100, '生活用品', '', '', '', '全新', '', 1),
(4, '外文書', '', 10, 9, '書籍', '111', '黃教授', '社館', '5成新', '外文系', 2),
(5, '統計書', '', 200, 0, '書籍', '111', '楊教授', '管理學院', '7成新', '', 2);

-- --------------------------------------------------------

--
-- 資料表結構 `seller_review`
--

CREATE TABLE `seller_review` (
  `review_id` int(11) NOT NULL,
  `user_id` int(11) DEFAULT NULL,
  `rating` tinyint(4) NOT NULL,
  `comment` text NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `seller_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- 資料表結構 `user`
--

CREATE TABLE `user` (
  `user_id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `email` varchar(100) NOT NULL,
  `role` varchar(20) NOT NULL DEFAULT 'user'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- 傾印資料表的資料 `user`
--

INSERT INTO `user` (`user_id`, `username`, `password`, `email`, `role`) VALUES
(1, '1', '1', 'erinfa@gmail.com', 'admin'),
(2, '2', '2', 'erinfa@gma', 'admin'),
(3, 'a', 'a', 'erin@gmail.com', 'user'),
(4, 'b', 'b', 'erinfa@gm', 'user');

--
-- 已傾印資料表的索引
--

--
-- 資料表索引 `announcements`
--
ALTER TABLE `announcements`
  ADD PRIMARY KEY (`announcement_id`);

--
-- 資料表索引 `cart`
--
ALTER TABLE `cart`
  ADD PRIMARY KEY (`cart_id`);

--
-- 資料表索引 `cart_item`
--
ALTER TABLE `cart_item`
  ADD PRIMARY KEY (`cart_item_id`);

--
-- 資料表索引 `contact_message`
--
ALTER TABLE `contact_message`
  ADD PRIMARY KEY (`message_id`);

--
-- 資料表索引 `orders`
--
ALTER TABLE `orders`
  ADD PRIMARY KEY (`orders_id`);

--
-- 資料表索引 `order_item`
--
ALTER TABLE `order_item`
  ADD PRIMARY KEY (`order_item_id`);

--
-- 資料表索引 `product`
--
ALTER TABLE `product`
  ADD PRIMARY KEY (`product_id`);

--
-- 資料表索引 `seller_review`
--
ALTER TABLE `seller_review`
  ADD PRIMARY KEY (`review_id`),
  ADD KEY `fk_review_user` (`user_id`);

--
-- 資料表索引 `user`
--
ALTER TABLE `user`
  ADD PRIMARY KEY (`user_id`);

--
-- 在傾印的資料表使用自動遞增(AUTO_INCREMENT)
--

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `announcements`
--
ALTER TABLE `announcements`
  MODIFY `announcement_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `cart`
--
ALTER TABLE `cart`
  MODIFY `cart_id` int(11) NOT NULL AUTO_INCREMENT COMMENT '購物車唯一流水號 (主鍵)', AUTO_INCREMENT=3;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `cart_item`
--
ALTER TABLE `cart_item`
  MODIFY `cart_item_id` int(11) NOT NULL AUTO_INCREMENT COMMENT '明細流水號(主鍵)', AUTO_INCREMENT=6;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `contact_message`
--
ALTER TABLE `contact_message`
  MODIFY `message_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `orders`
--
ALTER TABLE `orders`
  MODIFY `orders_id` int(11) NOT NULL AUTO_INCREMENT COMMENT '訂單唯一流水號(主鍵)', AUTO_INCREMENT=5;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `order_item`
--
ALTER TABLE `order_item`
  MODIFY `order_item_id` int(11) NOT NULL AUTO_INCREMENT COMMENT '訂單明細流水號(主鍵)', AUTO_INCREMENT=5;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `product`
--
ALTER TABLE `product`
  MODIFY `product_id` int(11) NOT NULL AUTO_INCREMENT COMMENT '商品唯一流水號 (主鍵)', AUTO_INCREMENT=6;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `seller_review`
--
ALTER TABLE `seller_review`
  MODIFY `review_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- 使用資料表自動遞增(AUTO_INCREMENT) `user`
--
ALTER TABLE `user`
  MODIFY `user_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- 已傾印資料表的限制式
--

--
-- 資料表的限制式 `seller_review`
--
ALTER TABLE `seller_review`
  ADD CONSTRAINT `fk_review_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`user_id`) ON DELETE SET NULL;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
