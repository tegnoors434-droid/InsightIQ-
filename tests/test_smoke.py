def test_project_structure():
    from pathlib import Path
    assert Path("src/data_loader.py").exists()
    assert Path("powerbi/POWER_BI_BUILD_GUIDE.md").exists()
