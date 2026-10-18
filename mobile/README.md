\# MERIS Mobile



Flutter mobile client for MERIS (Conversational Intelligence for Ocean Data).



\## Requirements



\- Flutter SDK compatible with the Dart constraint in `pubspec.yaml`

\- Android Studio or Android SDK for Android builds

\- The MERIS FastAPI backend running on port `8000`



\## Install dependencies



From the project root:



```powershell

cd mobile

flutter pub get

```



\## Run on an Android emulator



Start the backend from the project root:



```powershell

python -m uvicorn backend.api.src.main:app --host 0.0.0.0 --port 8000

```



In another terminal:



```powershell

cd mobile

flutter run

```



The default API URL, `http://10.0.2.2:8000`, is intended for the Android emulator.



\## Build an Android APK



From the `mobile` directory:



```powershell

flutter build apk --release --dart-define=MERIS\_API\_BASE\_URL=http://10.0.2.2:8000

```



For a physical Android device, replace the URL with an address reachable from that device. The backend must be running and reachable over the network.



\## Notes



\- The backend requires the MERIS data and DuckDB database configured in the project.

\- Do not commit local databases, API credentials, secrets, or generated build artifacts.

\- The Android cleartext HTTP configuration is intended for local development. Use HTTPS for a production deployment.



