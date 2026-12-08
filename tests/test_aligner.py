import os
import tempfile

import pandas as pd
import pytest

from met_annot_unifier.aligner.aligner import align_data_horizontally, align_data_vertically

NAMES_WITH_DOUBLE_QUOTES = ['"Cusculine', "Luteolin", 'Juruenolic Acid"', '5-"oxo" acid', "Quercetin"]


@pytest.mark.parametrize("align", [align_data_vertically, align_data_horizontally])
def test_alignment_keeps_every_sirius_row_with_double_quotes_in_names(align, tmp_path):
    sirius_file = tmp_path / "structure_identifications.tsv"
    rows = [
        f"{feature}_mapp_batch_00299_gf_sirius_{feature}\tIK{feature}\tC{feature}\t{name}"
        for feature, name in enumerate(NAMES_WITH_DOUBLE_QUOTES, start=1)
    ]
    sirius_file.write_text("\n".join(["mappingFeatureId\tInChIkey2D\tsmiles\tname", *rows]) + "\n")

    merged_data = align(sirius_file=str(sirius_file)).set_index("feature_id")

    assert merged_data["sirius_name"].to_dict() == dict(enumerate(NAMES_WITH_DOUBLE_QUOTES, start=1))


def test_align_data_vertically():
    # Mock data for GNPS, Sirius, and ISDB
    gnps_mock = pd.DataFrame({"#Scan#": [1, 2], "InChIKey-Planar": ["IK1", "IK2"], "Smiles": ["smile1", "smile2"]})
    isdb_mock = pd.DataFrame({
        "feature_id": [2, 3],
        "short_inchikey": ["IK2", "IK3"],
        "structure_smiles": ["smile2", "smile3"],
    })
    sirius_mock = pd.DataFrame({
        "mappingFeatureId": ["546_test_1", "546_test_3"],
        "InChIkey2D": ["IK1", "IK3"],
        "smiles": ["smile1", "smile3"],
    })

    # Create temporary files
    with (
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_gnps,
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_isdb,
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_sirius,
    ):
        gnps_mock.to_csv(tf_gnps.name, sep="\t", index=False)
        # pprint(gnps_mock)
        isdb_mock.to_csv(tf_isdb.name, sep="\t", index=False)
        # pprint(isdb_mock)
        sirius_mock.to_csv(tf_sirius.name, sep="\t", index=False)
        # pprint(sirius_mock)

        # Call the align_data function
        merged_data = align_data_vertically(tf_gnps.name, tf_isdb.name, tf_sirius.name)

    # Assertions
    assert "feature_id" in merged_data.columns
    assert "IK2D" in merged_data.columns
    assert "Sources" in merged_data.columns
    assert "SMILES" in merged_data.columns
    assert len(merged_data) == 3  # Expecting 3 merged rows

    # Check if 'Sources' column is correctly populated
    for source in ["gnps|sirius", "gnps|isdb", "isdb|sirius"]:
        assert source in merged_data["Sources"].values

    # Clean up: Remove temporary files
    os.remove(tf_gnps.name)
    os.remove(tf_sirius.name)
    os.remove(tf_isdb.name)


def test_align_data_splitted():
    # Mock data for GNPS, Sirius, and ISDB
    gnps_mock = pd.DataFrame({"#Scan#": [1, 2], "InChIKey-Planar": ["IK1", "IK2"], "Smiles": ["smile1", "smile2"]})
    sirius_mock = pd.DataFrame({
        "mappingFeatureId": ["546_test_1", "546_test_3"],
        "InChIkey2D": ["IK1", "IK3"],
        "smiles": ["smile1", "smile3"],
    })
    isdb_mock = pd.DataFrame({
        "feature_id": [2, 3, 4],
        "short_inchikey": ["IK2", "IK3", "IK4"],
        "structure_smiles": ["smile2", "smile3", "smile4|smile5"],
    })

    # Create temporary files
    with (
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_gnps,
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_sirius,
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_isdb,
    ):
        gnps_mock.to_csv(tf_gnps.name, sep="\t", index=False)
        # pprint(gnps_mock)
        sirius_mock.to_csv(tf_sirius.name, sep="\t", index=False)
        # pprint(sirius_mock)
        isdb_mock.to_csv(tf_isdb.name, sep="\t", index=False)
        # pprint(isdb_mock)

        # Call the align_data function
        merged_data = align_data_vertically(tf_gnps.name, tf_isdb.name, tf_sirius.name)

    # Assertions
    assert "feature_id" in merged_data.columns
    assert "IK2D" in merged_data.columns
    assert "Sources" in merged_data.columns
    assert "SMILES" in merged_data.columns
    assert len(merged_data) == 4

    print(merged_data)

    # Check if 'Sources' column is correctly populated
    for source in ["gnps|sirius", "gnps|isdb", "isdb|sirius", "isdb"]:
        assert source in merged_data["Sources"].values

    # Clean up: Remove temporary files
    os.remove(tf_gnps.name)
    os.remove(tf_sirius.name)
    os.remove(tf_isdb.name)


def test_align_data_vertically_partial():
    # Mock data for GNPS, Sirius, and ISDB
    gnps_mock = pd.DataFrame({"#Scan#": [1, 2], "InChIKey-Planar": ["IK1", "IK2"], "Smiles": ["smile1", "smile2"]})

    sirius_mock = pd.DataFrame({
        "mappingFeatureId": ["546_test_1", "546_test_3"],
        "InChIkey2D": ["IK1", "IK3"],
        "smiles": ["smile1", "smile3"],
    })
    isdb_mock = pd.DataFrame({
        "feature_id": [2, 3],
        "short_inchikey": ["IK2", "IK3"],
        "structure_smiles": ["smile2", "smile3"],
    })

    # Create temporary files
    with (
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_gnps,
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_sirius,
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_isdb,
    ):
        gnps_mock.to_csv(tf_gnps.name, sep="\t", index=False)
        # pprint(gnps_mock)
        sirius_mock.to_csv(tf_sirius.name, sep="\t", index=False)
        # pprint(sirius_mock)
        isdb_mock.to_csv(tf_isdb.name, sep="\t", index=False)
        # pprint(isdb_mock)

        # Call the align_data function
        merged_data = align_data_vertically(gnps_file=tf_gnps.name, isdb_file=tf_isdb.name)

    # Assertions
    assert "feature_id" in merged_data.columns
    assert "IK2D" in merged_data.columns
    assert "Sources" in merged_data.columns
    assert "SMILES" in merged_data.columns
    assert len(merged_data) == 3  # Expecting 3 merged rows

    # Check if 'Sources' column is correctly populated
    for source in ["gnps", "gnps|isdb", "isdb"]:
        assert source in merged_data["Sources"].values

    # Clean up: Remove temporary files
    os.remove(tf_gnps.name)
    os.remove(tf_sirius.name)
    os.remove(tf_isdb.name)


def test_align_data_horizontally():
    # Mock data for GNPS, Sirius, and ISDB
    gnps_mock = pd.DataFrame({
        "#Scan#": [1, 2, 4],
        "InChIKey-Planar": ["IK1", "IK2", ""],
        "Smiles": ["smile1", "smile2", ""],
    })
    sirius_mock = pd.DataFrame({
        "mappingFeatureId": ["546_test_1", "546_test_3"],
        "InChIkey2D": ["IK1", "IK3"],
        "smiles": ["smile1", "smile3"],
    })
    isdb_mock = pd.DataFrame({
        "feature_id": [2, 3],
        "short_inchikey": ["IK2", "IK3"],
        "structure_smiles": ["smile2", "smile3"],
    })

    # Create temporary files
    with (
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_gnps,
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_sirius,
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_isdb,
    ):
        gnps_mock.to_csv(tf_gnps.name, sep="\t", index=False)
        # pprint(gnps_mock)
        sirius_mock.to_csv(tf_sirius.name, sep="\t", index=False)
        # pprint(sirius_mock)
        isdb_mock.to_csv(tf_isdb.name, sep="\t", index=False)
        # pprint(isdb_mock)

        # Call the align_data function
        merged_data = align_data_horizontally(
            gnps_file=tf_gnps.name, isdb_file=tf_isdb.name, sirius_file=tf_sirius.name
        )

    # Assertions

    print(merged_data.columns)
    print(merged_data)
    assert "feature_id" in merged_data.columns
    assert "IK2D" not in merged_data.columns
    assert "sources_IK2D" in merged_data.columns
    assert "sources_number_IK2D" in merged_data.columns
    assert "sirius_Source" not in merged_data.columns
    assert len(merged_data) == 4  # Expecting 3 merged rows

    # Check if 'Sources' column is correctly populated
    for source in ["gnps|sirius", "gnps|sirius", "isdb|sirius", ""]:
        assert source in merged_data["sources_IK2D"].values

    # Clean up: Remove temporary files
    os.remove(tf_gnps.name)
    os.remove(tf_sirius.name)
    os.remove(tf_isdb.name)


def test_align_data_horizontally_partial():
    # Mock data for GNPS, Sirius, and ISDB
    gnps_mock = pd.DataFrame({
        "#Scan#": [1, 2, 4],
        "InChIKey-Planar": ["IK1", "IK2", ""],
        "Smiles": ["smile1", "smile2", ""],
    })
    sirius_mock = pd.DataFrame({
        "mappingFeatureId": ["546_test_1", "546_test_3"],
        "InChIkey2D": ["IK1", "IK3"],
        "smiles": ["smile1", "smile3"],
    })
    isdb_mock = pd.DataFrame({
        "feature_id": [2, 3],
        "short_inchikey": ["IK2", "IK3"],
        "structure_smiles": ["smile2", "smile3"],
    })

    # Create temporary files
    with (
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_gnps,
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_sirius,
        tempfile.NamedTemporaryFile(delete=False, suffix=".tsv", mode="w") as tf_isdb,
    ):
        gnps_mock.to_csv(tf_gnps.name, sep="\t", index=False)
        # pprint(gnps_mock)
        sirius_mock.to_csv(tf_sirius.name, sep="\t", index=False)
        # pprint(sirius_mock)
        isdb_mock.to_csv(tf_isdb.name, sep="\t", index=False)
        # pprint(isdb_mock)

        # Call the align_data function
        merged_data = align_data_horizontally(gnps_file=tf_gnps.name, sirius_file=tf_sirius.name)

    # Assertions

    print(merged_data.columns)
    print(merged_data)
    assert "feature_id" in merged_data.columns
    assert "IK2D" not in merged_data.columns
    assert "sources_IK2D" in merged_data.columns
    assert "sources_number_IK2D" in merged_data.columns
    assert "sirius_Source" not in merged_data.columns
    assert len(merged_data) == 4  # Expecting 3 merged rows

    # Check if 'Sources' column is correctly populated
    for source in ["gnps|sirius", "gnps", "sirius", ""]:
        assert source in merged_data["sources_IK2D"].values

    # Clean up: Remove temporary files
    os.remove(tf_gnps.name)
    os.remove(tf_sirius.name)
    os.remove(tf_isdb.name)


def test_align_data_horizontally_derives_missing_gnps_ik2d(tmp_path):
    gnps_file = tmp_path / "gnps.tsv"
    isdb_file = tmp_path / "isdb.tsv"
    pd.DataFrame({
        "#Scan#": [83],
        "Compound_Name": ["5-hydroxyectoine [M+H]+"],
        "Smiles": ["CC1=N[C@@H]([C@@H](O)CN1)C(O)=O"],
    }).to_csv(gnps_file, sep="\t", index=False)
    pd.DataFrame({
        "feature_id": [83],
        "short_inchikey": ["KIIBBJKLKFTNQO"],
        "structure_smiles": ["CC1=NC[C@H](O)[C@@H](C(=O)O)N1"],
    }).to_csv(isdb_file, sep="\t", index=False)

    merged_data = align_data_horizontally(gnps_file=str(gnps_file), isdb_file=str(isdb_file))
    feature = merged_data.loc[merged_data["feature_id"] == 83].iloc[0]

    assert feature["gnps_IK2D"] == "KIIBBJKLKFTNQO"
    assert feature["sources_IK2D"] == "gnps|isdb"
