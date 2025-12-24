CREATE USER 'myuser'@'localhost' IDENTIFIED BY 'mypassword';
GRANT ALL PRIVILEGES ON GestiuneBD.* TO 'myuser'@'localhost';
FLUSH PRIVILEGES;


ALTER USER 'myuser'@'localhost' IDENTIFIED WITH mysql_native_password BY 'mypassword';
FLUSH PRIVILEGES;

UPDATE mysql.user
SET host = '%'
WHERE user = 'myuser' AND host = 'localhost';
FLUSH PRIVILEGES;

SELECT user, host, plugin FROM mysql.user;
