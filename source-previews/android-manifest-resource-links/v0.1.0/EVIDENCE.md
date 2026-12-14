# Android Manifest Resource Links qualification

On canonical main 286cb16fd0d339882afb32dbbb41171a0e0817c3, the CLI resolved `@xml/admin` to `res/xml/admin.xml` and reported `@android:style/Theme.Material.Light.NoActionBar` separately as a framework reference. Zero missing local definitions. Five regression groups check resource qualifiers, value declarations, array names, public declarations without definitions, explicit framework/external references and XML DTD rejection. No manifest, build or Android device changes.
