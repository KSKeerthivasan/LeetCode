class Solution {
    public List<Integer> findWordsContaining(String[] words, char x) {
        ArrayList<Integer> arr = new ArrayList<>();
        int k=0;
        String d;
        outer:
        for(int i=0;i<words.length;i++){
            d=words[i];
            for(int j=0;j<d.length();j++){
                if(d.charAt(j)==x){
                    arr.add(i);
                    continue outer;
                }
            }
            k++;
        }
        return arr;

    }
}
