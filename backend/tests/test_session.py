from app.db.session import ssl_connect_args


def test_ssl_ca_turns_on_certificate_checks():
    assert ssl_connect_args("/etc/ssl/cert.pem") == {
        "ssl_ca": "/etc/ssl/cert.pem",
        "ssl_verify_cert": True,
        "ssl_verify_identity": True,
    }


def test_no_ssl_ca_leaves_the_connection_alone():
    assert ssl_connect_args(None) == {}
    assert ssl_connect_args("") == {}
