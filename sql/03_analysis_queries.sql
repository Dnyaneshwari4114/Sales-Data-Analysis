USE sales_db;

-- 1. Overall KPIs
SELECT COUNT(*) AS total_orders,
       SUM(o.quantity) AS units_sold,
       SUM(o.quantity * p.unit_price) AS total_revenue,
       ROUND(AVG(o.quantity * p.unit_price), 2) AS avg_order_value
FROM orders o
JOIN products p ON o.product_id = p.product_id;

-- 2. Monthly revenue trend
SELECT DATE_FORMAT(o.order_date, '%Y-%m') AS month,
       SUM(o.quantity * p.unit_price) AS revenue
FROM orders o
JOIN products p ON o.product_id = p.product_id
GROUP BY month
ORDER BY month;

-- 3. Top 5 products by units sold
SELECT p.product_name,
       SUM(o.quantity) AS units_sold,
       SUM(o.quantity * p.unit_price) AS revenue
FROM orders o
JOIN products p ON o.product_id = p.product_id
GROUP BY p.product_name
ORDER BY units_sold DESC
LIMIT 5;

-- 4. Revenue by category
SELECT p.category, SUM(o.quantity * p.unit_price) AS revenue
FROM orders o
JOIN products p ON o.product_id = p.product_id
GROUP BY p.category
ORDER BY revenue DESC;

-- 5. Top 10 customers
SELECT c.customer_name, c.city,
       COUNT(o.order_id) AS orders_placed,
       SUM(o.quantity * p.unit_price) AS total_spent
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN products p ON o.product_id = p.product_id
GROUP BY c.customer_id, c.customer_name, c.city
ORDER BY total_spent DESC
LIMIT 10;

-- 6. Customers who spent more than the average customer (subquery)
SELECT c.customer_name, t.total_spent
FROM (SELECT o.customer_id, SUM(o.quantity * p.unit_price) AS total_spent
      FROM orders o
      JOIN products p ON o.product_id = p.product_id
      GROUP BY o.customer_id) AS t
JOIN customers c ON c.customer_id = t.customer_id
WHERE t.total_spent > (SELECT AVG(x.total_spent)
                       FROM (SELECT SUM(o.quantity * p.unit_price) AS total_spent
                             FROM orders o
                             JOIN products p ON o.product_id = p.product_id
                             GROUP BY o.customer_id) AS x)
ORDER BY t.total_spent DESC;

-- 7. Cities with revenue above 10 lakh (HAVING)
SELECT c.city, SUM(o.quantity * p.unit_price) AS revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN products p ON o.product_id = p.product_id
GROUP BY c.city
HAVING revenue > 1000000
ORDER BY revenue DESC;
