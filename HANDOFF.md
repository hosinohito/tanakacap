# 現在の引き継ぎ

更新：2026-12-01。会話履歴なしで再開するための現在状態。過去の完了報告はここへ積み重ねない。

## 再開の順序

1. [AGENTS](AGENTS.md)とこの文書を読む。
2. 作業対象の[仕様](docs/SPEC.md)・下記の機能仕様と、[PROGRESS末尾](docs/PROGRESS.md)を確認する。古い仕様書内の日付付き記述には後続の訂正がある。
3. `git status`と現在の設定・実装を確認し、ユーザーの最新指示に従う。採用・撤回・保留を混同しない。

セットアップ・ビルド・起動・検証は[DEVELOPMENT](docs/DEVELOPMENT.md)。旧HANDOFFの詳細は[PROGRESSの移管履歴](docs/PROGRESS.md#2026-09-21旧handoffからの履歴移管)に残した。古い「次の作業」を現在の実行指示として扱わない。

## 現在の作業・公開状態

- **[0.1.7公開済み](https://github.com/hosinohito/tanakacap/releases/tag/v0.1.7)**：ユーザーが編集済みrelease/RELEASE_NOTES_0.1.7.mdの公開を承認。実写相対位置モードは未指定時ON、保存済みOFFは維持。目線は欠測状態から0.4秒保持後に従来復帰する。通信停止では既存の鮮度0.3秒後に猶予開始するため、最終観測から約0.7秒後に復帰開始。381 Pythonテスト、Unityビルド・実Playerの目線保持／motion検査成功。最新Playerはbuilds/player・builds/release-player、検査results/gaze-hold-20261201/motion.log、ビルドresults/gaze-hold-build-20261201.log。正式配布物はbuilds/releases/0.1.7/release-report.jsonを参照。監査のUI既定照合は追跡exampleとの完全一致へ更新。mainへpush済み、公開tag v0.1.7はcff9f2c。ユーザー編集本文と2ZIPのサイズ／SHAを公開APIで照合済み。記録results/github-release-0.1.7-published.json。混入監査0件、旧0.1.6不変。
- **別環境ビルド準備**：setupとCIに既存Python版／x64／CPython／Tk・Tclの事前検査、配布入口に基底Pythonの梱包必須ファイル検査を追加。既存venv不一致は保持して停止。虹彩LICENSEはsetupで追跡済み本文から準備し、モデル取得／再利用は期待SHAで検証する。Python380テストと現在環境のpreflight／配布入力検査成功。実別PCビルドはユーザー担当で未実施。手順はDEVELOPMENT、詳細はPROGRESS末尾。モデル実取得／依存更新は行わず、修正は0.1.7へ同梱済み。
- **配布ビルドのシェーダー依存**：lilToonはtcap書き出し元に必要で、配布Player／Exporterには不要。必須入力チェックとembedded lockを整理済み。Git追跡ファイルだけ・初回Libraryなし・lilToonなしの隔離ビルドと正規tcap比較描画／motion検査が成功。builds/player・builds/release-playerはこの候補へ更新済み。旧Playerはresults/liltoon-independent-20261201/previous-playerとprevious-release-playerに保持。比較と制限はPROGRESS末尾、結果は同ディレクトリrender-comparison/comparison-report.json。検証batの指定9/23録画・実写相対位置モードONは維持。原本tcapは不変。
- **現在の変更**：口・瞬きの補間を頭追従から分離し45/sへ統一。さらにユーザー指示で閉口基準の校正・開閉ヒステリシス・確実閉口時の開口残留解消とMMD「う」の閉口破りを修正。表示カメラから独立した「実写相対位置モード」、FPS操作・全構図正面リセット・自動保存／次回復元も実装済み。名称は最新ユーザー指定で統一し、内部image_position識別子は維持。Python361テスト、Unityビルド検査、実Player回帰成功。実際のマウス／キー操作感と閉口の実人物品質はユーザー確認待ち。口の条件・限界は[表情仕様](docs/EXPRESSION_PORTABILITY.md#閉口の基準と母音混合)、要件は[SPEC](docs/SPEC.md#口の追従と独立カメラ操作)、操作は[user_guide](docs/user_guide.txt)、結果はPROGRESS末尾。0.1.7へ同梱・公開済み。

- **[v0.1.6を正式公開済み](https://github.com/hosinohito/tanakacap/releases/tag/v0.1.6)**。ユーザーが比較後に公開を承認。原本再ビルド・Python350テスト・揺れ物/接触の人工検査・実Player検査・混入監査を実施。配布物は `builds/releases/0.1.6-final/release-report.json` 記載のpart01/part02だけ。GitHub上のサイズ・SHA256・承認済み本文を照合済み。公開タグのコミットはd6fa30f。旧0.1.6/途中候補はユーザー指示で削除済み。oversize-local-only.zipは非公開。監査はresults/public-data-audit-0.1.6-final.json、0件。
- **現在の検証環境**：builds/playerとbuilds/release-playerは最新閉口修正まで反映済み。ユーザー提供tcapの原本は不変。デスクトップtanakacap-test.batは指定9/23録画（20260923T064052-167149Z）＋最新版ユーザーアバターを起動する。検証用ui-settings.jsonだけ実写相対位置モードON、製品の未指定時既定もONへ変更し、保存済みOFFは維持。最新ログは `results/mouth-closure-20261201/motion.log`、ビルドは `results/mouth-closure-build-20261201.log`。入力数値は `results/mouth-closed-fix-20261201/numerical-report.json`。以前の独立性検査は `results/eyelid-20261201/`・`results/mouth-camera-20261201/`。本家との完全一致・他アバターでの品質は未確認。

- **0.1.6の内容**：色・標準手接触、腕の横伸展・肘ねじれの改善、画像内XY位置追従（既定OFF）、揺れ物安定化。リリースノート `release/RELEASE_NOTES_0.1.6.md` は承認済み。旧候補を再利用せず新しい配布物を使用する。指定録画は `results/comparison-takes/20260911T235327-031115Z/camera.avi`。

- **手接触**：SDK 3.7.0の実アバターコピーで標準10形状、許可6通り、Custom/Disabledと明示参照の保持を確認。左右接触・1800ステップ安定性・900フレーム録画経路・実Playerの動作/RGBA/Spout登録検査成功。新secondaryPhysics.version=2、旧version=1は従来のまま読む。利用者は新プラグインで再書き出しが必要。実人物の接触の見た目・本家物理との完全一致は未確認。仕様/数値/制限はSECONDARY_MOTION。エージェント生成tcapは衣装・表示状態がユーザーのアバターと異なったため削除済み。以後はデスクトップのユーザー提供 `avatar.tcap` を使用する。デスクトップtanakacap-test.batは録画+auto-customへ戻した。検証手順はDEVELOPMENT。
- **色修正**：描画をGammaからLinearへ統一し、指定tcapの花が白・茎が茶色になる症状を修正。builds/release-playerとbuilds/playerは手接触も含む修正版、配布済み0.1.5は旧版のまま。素材は`builds/releases/0.1.5/TanakaCap/avatars/hanalan.tcap`（綴り注意）、原本は`D:/work/vrc_projects/haoranRurukuPazyamaGorone - コピー`。原本は変更しない。比較画像/ログは`results/material-color/`、手検証用コピーは`results/hand-collision/project`。RGB/アルファ転送検査成功、実際のOBSシーン・ユーザーの見た目評価は未確認。


- 現在の課題は反対手ロール時の掌ピッチ変動と左指の握り追従不良。ユーザーのカメラ試験ログまで総合調査済み。送受信値の混線なし、片側目標固定の実骨試験でも直接連動なし。左指は有効なのに3Dの逆曲げ判定→0制限で握りが消える具体例あり。共通顔尺度だけの影響は最大約1.4度で主因ではない。推定の相対Z/掌基準と符号付き屈曲の解釈が優先調査対象。前腕±160度の到達可能角への復帰は修正・901観測/実骨/動作検査済み。[根拠と限界](docs/HAND_SIDE_AUDIT.md#カメラ試験の総合原因調査)。通常hingeの上限復帰に加え、両手5指の曲げ角度の絶対値化をユーザー指定で実装（左符号反転試行を置換し、右にも採用）。見た目確認待ち。関節別の元符号を調査し、一律の逆判定ではないことを確認（親指MCP・中指DIPは正側が多い）。保存元録画4本7,842フレームも共通条件で検証済み。1本は指の有効観測不足、残り3本でも動画・関節で傾向が異なり全反転の一般的妥当性は未成立。[全録画結果](docs/HAND_SIDE_AUDIT.md#全保存録画での関節別検証2026-09-23)。[関節別結果](docs/HAND_SIDE_AUDIT.md#左指ごと関節ごとの元の符号2026-09-23)。ユーザーが動画7秒台の異常を指摘し、7.7秒台の反対端への大回りを修正の副作用として確認。回転品質は合格ではなく再設計待ち。今回の右指停止の指摘はユーザーが勘違いとして撤回（以前からの左指屈曲課題とは別）。[最新調査](docs/HAND_SIDE_AUDIT.md#現在動画の指と7秒台の回り直し)。v0.1.5として公開指示あり。
- 顔ヨーは通常PnP経路で円周上の両目の投影弦長からacosで復元する方式を実装。正面10観測で基準取得、PnPの眼中心面距離で接近を補正。鼻は左右判定のみ。頭のピッチ・ヨー・ロール共通で可変速度追従を有効化（UI既定・ローカル保存値・通常PSランチャー）。[仕様と限界](docs/HEAD_YAW_AUDIT.md)。円周モデルの解釈はユーザー承認済み。最新901観測で数値確認、新旧比較動画で見た目の確認待ち。既存Playerで動作、再ビルド不要。
- ユーザー指定：別PCでのコピー・操作方法は、再度指示があるまで案内しない。
- READMEは公開入口、DEVELOPMENTは開発手順、HANDOFFは現在状態、PROGRESSは履歴に分離。別のCodexが再開できる情報を残すことが必須。
- 配布済み最新版は[v0.1.6](https://github.com/hosinohito/tanakacap/releases/tag/v0.1.6)。ローカル成果物は`builds/releases/0.1.6-final/TanakaCap/`。個人設定・実写・アバターは同梱していない。Exporterは標準手コライダー対応・無効明示コライダー除外を追加。
- リポジトリは`hosinohito/tanakacap`。この環境の作業ブランチ`master`から公開先`main`へプッシュする。履歴から旧アバターシーンを除去済み。再度の履歴書き換えは不要。[公開データ監査](docs/RELEASE_PRIVACY.md)を維持する。
- 配布モデルとランタイムの条件は監査済み。独自コードMIT。過去文書の「ライセンス未確定」を再開時の残件へ戻さない。根拠は[モデル](docs/MODEL_LICENSE_DECISIONS.md)・[ランタイム](docs/RUNTIME_LICENSE_DECISIONS.md)。

## 採用中の重要な方式

| 対象 | 現在の扱い・詳細 |
| --- | --- |
| 通信・UI | 部位別送受信を実装済み。旧通信との互換層を作らずGitで戻す方針。PythonとPlayerを対応する版で更新。更新速度表示はfpsへ統一。[設計](docs/PARTIAL_TRACKING_DESIGN.md) |
| 頭・顔 | 頭角度はPnPが通常。顔Zによるピッチは通常不採用。表情は既存キー優先、auto-customも選択可能。[表情](docs/EXPRESSION_PORTABILITY.md) |
| 腕の欠測 | 腕自体が有効なら保持した顔尺度で追従を続ける。全体欠測などでキャッシュを破棄。腕欠測は0.5秒待って1秒で机上姿勢、復帰0.5秒のイージング。[条件](docs/ARM_LOSS_POSE.md) |
| 肩 | 顔肩比の共通短縮補正・不確かな区間の保持・正面感度緩和。学習幅の短縮禁止は維持。[仕様](docs/SHOULDER_CONTINUOUS_CORRECTION.md) |
| 腕の補正 | 旧経路の「内側の手は前」は完全削除。他の前方補正は通常ON。頭回避は楕円体の近い表面へ手全体を移し、掌・指も対象。[整理](docs/ARM_CORRECTION_ISOLATION.md)・[接触](docs/HAND_HEAD_CONTACT.md) |
| 肘・手首 | 上腕に従属する曲げと連続スカラーねじりを分離。通常±160度。±90度・旧方式は実験UI、無制限は診断専用。[仕様](docs/ARM_ROTATION_COUPLED.md) |
| 指 | 可変速度追従を採用。信頼度の扱い・4フレーム法は維持。[仕様](docs/FINGER_FOLLOW.md) |
| 実験UI・性能 | 棚卸しと10項目追加済み。参考負荷は既存録画の同条件ベンチ由来。[項目・測定条件](docs/UI_EXPERIMENT_AUDIT.md) |
| 精度・高速化 | CUDA混合FP16を通常採用。FP32は実験UI。TensorRTはユーザーが不採用指定。遅くなった並行処理Hは撤回。[比較](docs/PRECISION_COMPARISON.md)・[採否](docs/FURTHER_OPTIMIZATION.md) |

## 未解決・保留と次の確認

- 上流のRTMW3Dバグ・更新も調査済み。元ONNXは現在の公開版とハッシュ一致、今回の左右Z問題の修正版は確認できない。同一条件FP32比較901観測を実行し、左右Z/屈曲非対称が元FP32 ONNXでも残ることを確認。FP16化だけが原因ではない。公式PyTorch対既存ONNX・自前再変換も80共通入力で比較済み。Zのargmax10640点全一致、再変換で改善なし。[結果と再開素材](docs/HAND_SIDE_AUDIT.md#元pytorchと自前onnxの比較)。**全身交換候補を調査済み。新しさ・配布条件・速度の全条件を満たす新候補は未発見。SAM系は独自契約と速度の課題がある条件付き候補、他の主要新候補は非商用または別人体モデル契約で除外。**[候補と一次資料](docs/WHOLEBODY_MODEL_CANDIDATES.md)。他製品の採用技術も同文書に整理済み。MediaPipe部位別構成の採用例を確認したが、新モデルや品質改善の証明ではなく、追加実装は未指示。交換・追加導入は未実行、次は採用候補と許容条件の判断。手専用別モデル探索は行わない。[FP32結果](docs/HAND_SIDE_AUDIT.md#fp32での左右反転再検証)。通常FP16を維持。両手の指を絶対値化済み。右への追加適用時も保存4本7,842フレームで左の値が変わらないことを確認。[仕様と掌XY案の保留課題](docs/FINGER_FOLLOW.md)。[調査範囲と根拠](docs/HAND_SIDE_AUDIT.md#公開バグ報告と更新状況の調査)。

- **左右の手の連動・左指**：ユーザーがカメラ試験済み。同じロール連動は出ず、反対手のピッチと左握りの問題あり。ログ `results/hand-realtime/20260923T070155-023807Z/`、詳細診断 `results/hand-causality-final-20260923/`。マーカーなし/実写保存なしのため実動作と各区間の正解照合は未完了。左右共有は未検出。上限復帰の修正結果は `results/twist-recovery-20260923/`。左右反転検証901観測が完了し、同じ左右の処理へ戻しても指の曲げ左右差が逆転、Zだけ移植で再現。主にモデルのZ出力の左右非対称性を示す。指は符号反転から両手の絶対値化へ変更済み。既存動画は左のみ絶対値化した時点。右の絶対値化の見た目は未確認。7秒台の掌反転はXY三角形の表裏反転もありZだけに限定しない。[結果](docs/HAND_SIDE_AUDIT.md#入力左右反転によるモデルの対称性検査)。正解の握りの確認と対処設計が次の課題。公式座標復号との一致だけでは独自の指解釈を保証しない。[詳細](docs/HAND_SIDE_AUDIT.md#上限復帰と指の解釈の再確認)。前の実写録画は `results/comparison-takes/20260923T064052-167149Z`、右手だけの動作は6秒・15秒。人工入力の成功を症状の解決と扱わない。
- **肘のねじれの見た目**：新方式の人工入力・録画比較は完了したが、改善の最終評価はユーザー待ち。通常±160度を維持し、制限を狭める／無制限にする変更を独断で採用しない。
- **肩の過抑制**：前傾・接近時の抑制とともに胴体ひねりも小さくなった区間があり、見た目の確認が残る。
- **指の振動、欠測・復帰**：人工入力と動作検証は済んでいるが、実人物の品質評価は未完了。最新の指試験に使った録画短区間には有効な指観測がなかった。
- **瞼**：ユーザー追加指示で描画側の瞬きを頭角度から分離し、左右別に45/s追従を実装・人工／実Player検査済み。入力の閉眼値の小ささと平滑化による減衰は別の残件で、固定閾値・4フレーム法・目線の変更は未採用。[表情仕様](docs/EXPRESSION_PORTABILITY.md#瞬きの時間追従)、過去の[入力監査](docs/EYELID_INPUT_AUDIT.md)。実人物の見た目は未確認。瞬きに伴う頭ピッチの話は対象外指定。
- **汎用性・長時間品質**：他アバター、別PC、他カメラ、通常OBSシーン、最新構成の長時間安定性・端から端の遅延は、個別の検証範囲を越えて合格扱いしない。[検証](docs/PHASE4_VALIDATION.md)。
- **追加開発**：標準手・指コライダーの継承は実装・人工/録画検証済み（上記）。従来の揺れ物追加調整終了は今回の新規依頼以外に維持。音声口パクは将来課題。舌・デモ専用アバター経路は撤去済みで復活させない。手続き的なデモモーション入力は維持する。
- 次の機能実装はユーザーの指示・見た目評価を受けてから選ぶ。フェーズ全体を完了扱いしない。[フェーズ文書](docs/IMPLEMENTATION_PHASES.md)内の古い未実装一覧は、現在の上記状態・機能仕様と照合する。

## このPCの検証素材・実行方法

プロジェクトは`D:\work\tanakacap`。以下はローカル専用でGit管理外。別インスタンスは存在を確認して使い、別PCにない場合に自動生成済みと仮定しない。

| 用途 | 場所 |
| --- | --- |
| 閉口修正後・実写相対位置モードの指定9/23動画 | `results/mouth-closed-fix-20261201/avatar.mp4`。901観測・30.033秒・1280×720/30fps。最新閉口修正＋実写相対位置モードON、正規ユーザーtcap/auto-custom、頭可変・標準正面・顔サイズ由来Zを維持。全編復号済み。既存キー方式／auto-customの人工閉口比較も同階層。条件/SHAはreport.json、実人物品質は確認待ち |
| 瞬き独立化後・指定9/23録画の現状動画 | `results/mouth-camera-video-20261201-take0923/avatar.mp4`。901枚・30.033秒・1280×720/30fps、正規ユーザーtcap/auto-custom。最新の口・瞬き独立化を含む。現行FP16再推論と撮影時計から再生、標準正面・画像位置追従OFF。全編復号済み。実際は閉口なのに開く問題は調査のみで未修正 |
| 口追従・独立カメラ実装後の旧動画 | `results/mouth-camera-video-20261201/avatar.mp4`。9/11保存1200観測、40.033秒・30fps・1201枚、正規ユーザーtcap/auto-custom。追加の瞬き独立化は含まない。標準正面・画像位置追従OFF、保存構図は不使用。操作デモや新旧比較ではなく現状1本。全編復号済み、口の品質はユーザー確認待ち |
| 通常の検証アバター | `builds/player/avatars/haolan.tcap`。ユーザー提供の `C:/Users/LLMTEST/Desktop/avatar.tcap` と同一（SHA256 `0ADC289B5B2B1C871573FEF108C6AAC0EB8310F82ED7F95D34D52872C67D2C44`）。auto-customを適用。エージェントが独自に再書き出したアバターへ戻さない。廃止済みデモ専用キーは使わない |
| 今回の症状のアバター | `builds/releases/0.1.3/TanakaCap/avatars/avatar.tcap`（改変済みHAOLAN）。人工入力の調査結果は`results/hand-sides-modified-20260923/`、配布版は`results/hand-sides-release-20260923/` |
| 円周ヨー・ひとつ前の撮影の動画 | `results/avatar-videos/head-yaw-previous-full-20260924/after.mp4`。9/21撮影の全901フレーム約30秒。同階層`side-by-side.mp4`は左=旧ヨー＋固定、右=円周ヨー＋可変。入力は`results/head-yaw-previous-full-20260924/`。`previous-take`名の旧出力は40フレームの試行なので使わない |
| 円周ヨー＋可変追従の9/23撮影動画 | `results/avatar-videos/head-yaw-circle-20260923/after.mp4`。比較は同階層`side-by-side.mp4`、左=旧比率ヨー＋固定追従、右=円周ヨー＋可変追従。両手はどちらも絶対値化、改変済みHAOLAN/auto-custom、901フレーム約30秒。入力は`results/head-yaw-video-20260923/` |
| 左のみ絶対値化時点の動画 | `results/avatar-videos/finger-absolute-20260923/after.mp4`。比較は同階層`side-by-side.mp4`、左=旧符号反転、右=絶対値化。最新録画901フレーム約30秒、改変済みHAOLAN/auto-custom。入力と数値検証は`results/finger-absolute-video-20260923/` |
| 旧・左指符号反転の比較動画 | `results/avatar-videos/finger-sign-20260923/side-by-side.mp4`。左画面=変更前、右画面=旧左指符号反転。現在の絶対値化の動画ではない。数値と再生入力は`results/finger-sign-20260923/`。最新録画・改変済みHAOLAN/auto-custom。掌XY案は将来課題として未実装 |
| 入力左右反転の比較動画 | `results/avatar-videos/hand-mirror-20260923/side-by-side.mp4`。左画面=元入力、右画面=反転推論・左右復元。数値は `results/hand-mirror-corrected-20260923/summary.json` |
| 最新の上限復帰修正アバター動画 | `results/twist-recovery-20260923/avatar-current.mp4`。最新録画由来、改変済みHAOLAN/auto-custom、約30秒。見た目確認待ち |
| 現在の録画 | `results/comparison-takes/20260923T064052-167149Z/camera.avi` |
| 肘の4条件・6本比較 | `results/avatar-videos/arm-rotation-coupled-final/` |
| 掌・指の頭接触比較 | `results/avatar-videos/hand-head-contact/` |
| 前方補正の単独比較 | `results/avatar-videos/arm-corrections-final/` |
| 個人設定 | `ui-settings.json`。以前の試験版の設定は`builds/releases/0.1.3-ui-audit-final/TanakaCap/ui-settings.json`に保持 |

- デスクトップの`tanakacap-test.bat`は`run-ui.ps1 -AutoCustom -RecordedTest`を起動する。UIで録画を確認し「保存して開始」。有効な保存動画選択は保持されるため、必要なら上の録画を指定する。
- ランチャー再生成は`tools/update-desktop-launcher.ps1`。比較batはデスクトップの`tanakacap-tools/`。再生方法を変えたらこの手順とランチャーを同時に更新する。
- 実写は表示しない。録画検証を基本とし、エージェントの実カメラ試験には明示指示または事前相談が必要。
- 最新の機能検証は315 Python tests、実Tk、Unity回転・接近・欠測復帰、録画と配布構成の起動。[詳細](docs/UI_EXPERIMENT_AUDIT.md)。文書整理ではこれらを再実行していない。
- 次のコード変更では関連テストを選び、必要に応じてPlayerを再ビルド。ZIP不要なら`build-release.bat -NoZip -Version <未使用版名>`。手順はDEVELOPMENT／RELEASE_BUILDを参照する。

## コピー・公開時の注意

文書のみの変更では別PCのアプリ更新は不要。v0.1.4を試す場合は配布の両ZIPを同じ新規フォルダーへ展開し、自分のアバターを選ぶ。ローカル試験版は生成された`TanakaCap/`全体をコピーし、Playerのexeだけを移さない。

旧履歴のバックアップや原本・録画・個人設定はローカル保持のまま公開しない。認証情報を文書へ貼らない。プッシュ成否は実際の応答で確認し、承認待ちの中断を成功扱いしない。
