CREATE USER 'myuser'@'localhost' IDENTIFIED BY 'mypassword';
GRANT ALL PRIVILEGES ON GestiuneBD.* TO 'myuser'@'localhost';
FLUSH PRIVILEGES;
