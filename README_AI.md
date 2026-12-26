# Precision screwdriver version 3

Edit config/part_details/<id>/working.yaml for a printable design and working_oomp_populate.py for the representative build and its steps. The handle choice comes from round shaft diameter. Cap markings identify the drive independently. A combination does not establish the existence or fit of a particular bit.

Run `python action_make_all.py` for the full build. Populate declares the designs, working_oomp materialises the full IDs, and the catalogue rebuilds the sheets and book. working_pieces checks five print stations. working_selection publishes the selector after the printer projects. For unchanged CAD and scene inputs use `python action_generate_readmes.py`. Run `python verify_screwdriver_version_3.py` and `python -m unittest discover -s tests -q` before release.
