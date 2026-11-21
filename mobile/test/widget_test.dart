import 'package:flutter_test/flutter_test.dart';
import 'package:mobile/main.dart';

void main() {
  testWidgets('MERIS app starts successfully', (WidgetTester tester) async {
    await tester.pumpWidget(const MerisApp());

    expect(find.text('MERIS'), findsOneWidget);
  });
}
