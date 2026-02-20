<?php
//CREATE TABLE food_data (
//    id INT(6) UNSIGNED AUTO_INCREMENT PRIMARY KEY,
//    machine VARCHAR(30) NOT NULL,
//    location VARCHAR(30) NOT NULL,
//    status VARCHAR(30) NOT NULL,    
//	rh_value VARCHAR(30) NOT NULL   
//)
$host = '<db_host>';
$username = 'db_user';
$password = '<db_pass>';
$database = '<db_name>';

$conn = new mysqli($host, $username, $password, $database);

if ($conn->connect_error) {
    die("Connection failed: " . $conn->connect_error);
}
?>