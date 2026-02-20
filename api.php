<?php

require_once 'db_config.php';


header('Content-Type: application/json');


if ($_SERVER['REQUEST_METHOD'] === 'GET') {
	if (isset($_GET['machine'])){
		$Machine = $_GET['machine'];
		$query = "SELECT rh_value,status FROM food_data WHERE machine='$Machine'"; 
		$result = $conn->query($query);
		if ($result) {
			$data = array();
			while ($row = $result->fetch_assoc()) {
				$data[] = $row;
			}
        $conn->close();
		echo json_encode($data);
		} else {
			http_response_code(500); // Internal server error
			echo json_encode(array("message" => "Error fetching data from the database."));
		}
	} else {
    http_response_code(405); // Method not allowed
    echo json_encode(array("message" => "Method not allowed."));
	}	
}
?>