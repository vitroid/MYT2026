共著者2に読んでもらい、以下の意見をもらいました。その中の、"|"ではじまる行は私のコメントです。

---

内容に注文はあまりないのですが、文章がよろしくないと思います。

1. 文章の各段階で、読者がどの程度の情報を持っているか意識してください。初読の人にとって未知の用語やアイデアが説明なしに使われている部分が目立ちます。筆者にとっては自明なことなので、気が付きにくいのかもしれませんね。

abstractでは、"rientation statistics on six-membered rings", "ideal ice-rule atlas", "multipole scores of molecular-dipole", "periodic residual order diluted by real-space averages", "intermediate Rahman–Stillinger configurations", "unit-cell Bragg residuals"などが未定義で、読者に伝わらない用語になっています。削除するか、わかりやすい別の表現にするべきだと思います。

| これは同意します。Abstractは背景知識がや用語定義なしに読めるべきで、もっと簡潔にしていいと思います。

Introductionでも、上記の用語が未定義や説明不足のまま使われています。読者が理解できる(少なくともどのようなものか想像できる)程度の説明を加えてください。

Appendixや引用した文献で定義されている用語であっても、本文で使うのなら、本文で説明をいれてください。"class", "embedding", "ideal ice-rule atlas"などがこれに該当します。(なおatlasは、地図ではなく地図帳という意味なので、不適切な用語です。また、地図(map)も一般に一対一の対応関係の場合に使う用語なので、これもちょっとおかしい気がします。distributionが適切でしょう)

結果を読まないとわからないこと、もしくは結果を読めば済むことがその前の序論や方法のセクションにしばしば書かれていることも気になりました。例えばIntroductionに"Incomplete randomization can therefore leave coherent Bragg intensity inherited from the parent lattice even after real-space statistical distributions have become indistinguishable from those of a fully disordered state"とありますが、これは結果に書くだけで良いと思います。Introやmethodではここまで具体的に書かず、「逆格子空間の秩序を調べたい」という程度の動機を書くだけで十分ではないでしょうか。

それぞれの指標で無秩序と見做せる閾値が方法のセクションで決められていますが、実際に指標の具体的な値が出てくるのは結果のセクションです。閾値も結果のところで決めたほうがわかりやすいと思います。

単純に説明不足なところも目立ちました。特にSec. II-BやAppendixには、私でもわからないところがありました。よその人はもっとわからないでしょう。

2. 英語が不自然です。最近のAIはかなり賢くなりましたが、日本語の特徴が強い文を入れると変な英語になる傾向があります。元の和文がないので推測ですが、おそらく主語が省略されていることが多いように感じます。AIの場合、短い文や文脈がはっきりした文章なら主語を補完してくれますが、そうでない場合はぎこちない英語が返ってくることがあります。ちなみにこの「AIの場合...」の文はそういう悪い例です。DeepLに入れたら酷い英語になりました(With AI, it will fill in the subject for short sentences or those with clear context, but in other cases, it may produce awkward English)。Geminiはだいぶ賢いですね(AI can naturally supply missing subjects for short or clear-context sentences; otherwise, it returns awkward English)。ただし、元の文とは形が変わっています。この場合はうまく行っていますが、場合によっては違う意味になってしまうこともあるでしょう。文が長く複雑だと、変な結果になることが多いように感じています。私がAI翻訳を使う場合は、主語と述語が明白なできるだけ短い日本語を入力するように意識しています。

| これについては、今の原稿は日本語を訳しているわけではなく、むしろ英語をもとに日本語を生成しているはずです。英語がつたないなら、それはひとえにAIの生成した文章がよくないということでしょう。

名詞の形容詞化もあまり多用しないほうが良いと思います。"Bernal–Fowler ice-rule compliance", "unit-cell periodicity"などですね。日本語と違い、英語ではそれほど使いません。

3. 最終結果の指標しか載っていませんが、もう少し途中結果があるとわかりやすいかもしれません。例えば構造因子についてはEq. 10の図しかありませんが、その前のEq. 9についても示してもらえると読者の理解が深まると思います。

| これについてはすこし時間をかけて検討します。

4. 前回もコメントしましたが、大きなフラグメントを使う意義がわかりませんでした。Figure 1のb-dはどれも六員環で構成されています。六員環の統計で無秩序と判定された構造が、b-dのフラグメントを使ったら秩序があると判定されることがありうるのでしょうか？そう言った水素結合ネットワークの例を具体的に挙げることはできますか？どんなに架空的なものでもかまいません。

| 明らかな秩序を見分けるもの、というよりは、中距離相関も含めて均質なランダムさを実現できているかどうかを確認するための手法です。アルゴリズム由来の不均質性や、シャッフル不足が反映されるはずだと思いますが、実際にはそのようなデータの例がない(Geniceは性能よすぎる)ので、納得してもらえないのかなと思います。
