const B=require('./core2.js');
console.log(B.solveExamples('[3,1,2] => [1,4,9]\n[5,4] => [16,25]\n[2,2,7] => [4,4,49]\n[9,0] => [0,81]'));
console.log(B.solveExamples('алгоритм для алгоритмов => АДА\nтайный ключ => ТК\nкот дом мир => КДМ\nлуна идея => ЛИ'));
console.log(B.solveExamples('[[1,0],[0,0]] => [[0,1],[0,0]]\n[[1,1],[0,1]] => [[1,1],[1,0]]\n[[0,0],[1,0]] => [[0,0],[0,1]]'));
console.time('логика');console.log(B.solveLogic('(a^b)^c'));console.timeEnd('логика');
console.log(B.solveLogic('(a&b)|(b&c)|(a&c)'));
console.time('язык');console.log(B.decipher(B.loCorpus(60,7).join('\n')));console.timeEnd('язык');
console.log(B.voice({исход:4,ответ:'закона нет'},{новое:false,Ж:0.8}));
console.log(B.voice({исход:2,ответ:'a(n)=a(n−1)+a(n−2)'},{новое:true,Ж:0.8,похоже:'спирали подсолнуха'}));
