def test_package_imports_and_has_version():
    import rag_dg
    assert isinstance(rag_dg.__version__, str)
    assert rag_dg.__version__.count(".") >= 1
