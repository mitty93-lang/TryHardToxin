# Source administrator declaration replay

The checker replayed the exact canonical source manifest and default `res/xml/admin.xml`. It found one metadata binding, the expected receiver action and binding permission, one referenced default XML definition, and zero administrator policy grants. Regression cases exercised extra grants, qualified overrides, duplicate or missing resources, mismatched binding or action, and malformed declarations.

Neither the Android source nor the CI workflow was changed. No APK included.
