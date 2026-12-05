<?php

// Фрагмент из задания LAB 4 для статического код-ревью.
// Ранний выход защищает от случайного выполнения при подключении файла.
// Строки с дополнительным отступом в комментариях показывают предлагаемый код.
return;

// CWE-598. GET передаёт пароль в URL, который может сохраниться в истории и логах.
// Для рабочего PHP-сервиса перевести форму на method="post", принимать её через HTTPS
// и исключить пароль из журналов. Условие входа заменить следующей строкой.
//     if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST' && ($_POST['Login'] ?? '') === 'Login') {
if( isset( $_GET[ 'Login' ] ) ) {
	// Get username
	// Заменить чтение имени из GET.
	//     $user = $_POST['username'] ?? null;
	$user = $_GET[ 'username' ];
	// Get password
	// Заменить чтение пароля из GET и проверить оба значения перед обращением к БД.
	//     $pass = $_POST['password'] ?? null;
	//     if (!is_string($user) || $user === '' || strlen($user) > 64 ||
	//         !is_string($pass) || $pass === '' || strlen($pass) > 256) {
	//         http_response_code(400);
	//         $html .= '<p>Некорректный запрос.</p>';
	//         return;
	//     }
	$pass = $_GET[ 'password' ];
	// CWE-916. Быстрый MD5 без соли не подходит для хранения паролей.
	// Удалить md5() при входе. Хеш для поля users.password (VARCHAR(255))
	// вычислять при установке нового пароля при наличии Argon2id в PHP.
	//     $storedHash = password_hash($newPassword, PASSWORD_ARGON2ID);
	// Для записей со старым MD5 предусмотреть сброс пароля.
	// При входе передать исходный пароль в password_verify() ниже.
	$pass = md5( $pass );

	// CWE-307. Сервер допускает неограниченное число попыток входа.
	// Для стенда с одной учётной записью добавить общий лимит пяти попыток за минуту.
	// Миграция MySQL создаёт одну строку для всех запросов.
	// CREATE TABLE login_budget (id TINYINT PRIMARY KEY, attempts INT NOT NULL, expires_at DATETIME NOT NULL) ENGINE=InnoDB;
	// INSERT INTO login_budget (id, attempts, expires_at) VALUES (1, 0, CURRENT_TIMESTAMP);
	// Вставить блок перед запросом пользователя. Один UPDATE при включённом autocommit
	// проверяет и расходует лимит даже при параллельных входах.
	// Перед открытием соединения включить mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT).
	//     $db = $GLOBALS['___mysqli_ston'];
	//     try {
	//         $db->query(
	//             'UPDATE login_budget SET '
	//             . 'attempts = IF(expires_at <= NOW(), 1, attempts + 1), '
	//             . 'expires_at = IF(expires_at <= NOW(), NOW() + INTERVAL 60 SECOND, expires_at) '
	//             . 'WHERE id = 1 AND (expires_at <= NOW() OR attempts < 5)'
	//         );
	//         if ($db->affected_rows !== 1) {
	//             http_response_code(429);
	//             header('Retry-After: 60');
	//             $html .= '<p>Слишком много попыток. Повторите вход через минуту.</p>';
	//             return;
	//         }
	// Check the database
	// CWE-89. Имя из запроса включается в текст SQL.
	// Заменить $query подготовленным запросом. Поле users.user должно быть уникальным.
	//         $stmt = $db->prepare('SELECT password, avatar FROM users WHERE user = ?');
	//         $stmt->bind_param('s', $user);
	$query  = "SELECT * FROM `users` WHERE user = '$user' AND password = '$pass';";
	// CWE-209. Текст ошибки СУБД попадает в HTTP-ответ.
	// Заменить вызов mysqli_query() с or die(). Завершить открытый выше блок try.
	//         $stmt->execute();
	//         $stmt->bind_result($storedHash, $avatar);
	//         $found = $stmt->fetch() === true;
	//         $stmt->close();
	//     } catch (mysqli_sql_exception $error) {
	//         error_log('Login database error ' . $error->getCode());
	//         http_response_code(500);
	//         $html .= '<p>Вход временно недоступен.</p>';
	//         return;
	//     }
	$result = mysqli_query($GLOBALS["___mysqli_ston"],  $query ) or die( '<pre>' . ((is_object($GLOBALS["___mysqli_ston"])) ? mysqli_error($GLOBALS["___mysqli_ston"]) : (($___mysqli_res = mysqli_connect_error()) ? $___mysqli_res : false)) . '</pre>' );
	// Заменить проверку числа строк проверкой пароля. Строки с mysqli_fetch_assoc()
	// и присваиванием $avatar удалить. Значения уже получены через bind_result().
	//     if ($found && password_verify($pass, $storedHash)) {
	if( $result && mysqli_num_rows( $result ) == 1 ) {
		// Get users details
		$row    = mysqli_fetch_assoc( $result );
		$avatar = $row["avatar"];
		// Login successful
		// CWE-79. Имя пользователя выводится в HTML без контекстного экранирования.
		// Заменить строку приветствия, экранировав имя для HTML.
		//         $safeUser = htmlspecialchars($user, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
		//         $html .= "<p>Welcome to the password protected area {$safeUser}</p>";
		$html .= "<p>Welcome to the password protected area {$user}</p>";
		// CWE-79. Заменить вывод avatar формированием пути к локальному каталогу
		// DVWA по допустимому имени файла и экранированием для HTML-атрибута.
		//         $avatarFile = is_string($avatar) ? basename($avatar) : '';
		//         if (preg_match('~\A[a-z0-9_-]+\.(?:png|gif|jpe?g)\z~i', $avatarFile)) {
		//             $avatarUrl = DVWA_WEB_PAGE_TO_ROOT . 'hackable/users/' . $avatarFile;
		//             $safeAvatar = htmlspecialchars($avatarUrl, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
		//             $html .= "<img src=\"{$safeAvatar}\" />";
		//         }
		$html .= "<img src=\"{$avatar}\" />";
	}
	else {
		// Login failed
		$html .= "<pre><br />Username and/or password incorrect.</pre>";
	}
	((is_null($___mysqli_res = mysqli_close($GLOBALS["___mysqli_ston"]))) ? false : $___mysqli_res);
}
?>
